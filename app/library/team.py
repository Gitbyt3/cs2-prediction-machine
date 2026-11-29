import asyncio
from datetime import date, timedelta

from cs2api import CS2

from app.library.exceptions import TeamAPIError
from app.library.models import (
    Match,
    TeamNews,
    TeamProfile,
    TeamStats,
    TeamSummary,
    Transfer,
)


class CS2Team:
    def __init__(self):
        """Initialize the API client."""
        self._client = CS2()

    async def __aenter__(self):
        """Enter async context manager - returns self."""
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Exit async context manager - ensures client is closed."""
        await self._client.close()

    async def close(self):
        """Explicitly close the underlying client.

        This method can be called directly or via the context manager's `__aexit__`.
        """
        await self._client.close()

    async def query_team(self, name: str, limit: int = 4) -> list[TeamSummary]:
        try:
            team_data = await self._client.search_teams(name, limit)
            return [TeamSummary.model_validate(t) for t in team_data["results"]]
        except Exception as e:
            raise TeamAPIError(f"Failed to query team '{name}': {e}") from e

    async def team_matches(
        self, team_id: int, limit: int = 50, days: int = 180
    ) -> list[Match]:
        """Finished matches over the last `days` days, newest first."""
        today = date.today()
        params = {
            "scope": "widget-map-pool",
            "page[offset]": "0",
            "page[limit]": str(limit),
            "sort": "-start_date",
            "filter[matches.status][in]": "finished",
            "filter[matches.team_ids][overlap]": str(team_id),
            "filter[matches.start_date][lt]": today.isoformat(),
            "filter[matches.start_date][gt]": (
                today - timedelta(days=days)
            ).isoformat(),
            "filter[matches.discipline_id][eq]": "1",
            "with": "teams,tournament,ai_predictions,games,match_maps",
        }
        try:
            match_data = await self._client._api._make_request("/matches", params)
            return [Match.model_validate(m) for m in match_data["results"]]
        except Exception as e:
            raise TeamAPIError(
                f"Failed to query matches for team {team_id}: {e}"
            ) from e

    async def team_upcoming_matches(
        self, team_id: int, limit: int = 100
    ) -> list[Match]:
        """Upcoming and in-progress matches, newest first."""
        params = {
            "scope": "widget-matches",
            "page[offset]": "0",
            "page[limit]": str(limit),
            "sort": "-start_date",
            "filter[matches.status][in]": "upcoming,current",
            "filter[matches.discipline_id][eq]": "1",
            "with": "teams,tournament,ai_predictions,games,streams",
        }
        try:
            as_team1, as_team2 = await asyncio.gather(
                *(
                    self._client._api._make_request(
                        "/matches",
                        {**params, f"filter[matches.{slot}][eq]": str(team_id)},
                    )
                    for slot in ("team1_id", "team2_id")
                )
            )
            matches = sorted(
                as_team1["results"] + as_team2["results"],
                key=lambda m: m["start_date"],
                reverse=True,
            )
            return [Match.model_validate(m) for m in matches[:limit]]
        except Exception as e:
            raise TeamAPIError(
                f"Failed to query upcoming matches for team {team_id}: {e}"
            ) from e

    async def team_news(self, slug: str, limit: int = 5) -> list[TeamNews]:
        try:
            team_data = await self._client.get_team_data(slug)
            tags = {slug, *(t["slug"] for t in team_data["tags"])}
            news_data = await self._client.get_team_news(",".join(tags), limit)
            return [TeamNews.model_validate(n) for n in news_data["results"]]
        except Exception as e:
            raise TeamAPIError(f"Failed to query news for team '{slug}': {e}") from e

    async def team_stats(self, slug: str, days: int = 180) -> TeamStats:
        """Stats over the last `days` days."""
        today = date.today().isoformat()
        start = (date.today() - timedelta(days=days)).isoformat()
        try:
            general = await self._client._api._make_request(
                f"/teams/{slug}/general_stats",
                {"filter[start_date_to]": today, "filter[start_date_from]": start},
            )
            advanced = await self._client._api._make_request(
                f"/teams/{slug}/advanced_stats",
                {"filter[begin_at_to]": today, "filter[begin_at_from]": start},
            )
            return TeamStats.model_validate(
                {
                    "general_stats": general or None,
                    # Upstream returns a one-element list
                    "advanced_stats": advanced[0] if advanced else None,
                }
            )
        except Exception as e:
            raise TeamAPIError(f"Failed to query stats for team '{slug}': {e}") from e

    async def team_details(self, slug: str) -> TeamProfile:
        try:
            return TeamProfile.model_validate(await self._client.get_team_data(slug))
        except Exception as e:
            raise TeamAPIError(f"Failed to query details for team '{slug}': {e}") from e

    async def team_transfers(self, team_id: int, limit: int = 10) -> list[Transfer]:
        try:
            transfer_data = await self._client.get_team_transfers(team_id, limit)
            return [Transfer.model_validate(t) for t in transfer_data["results"]]
        except Exception as e:
            raise TeamAPIError(
                f"Failed to query transfers for team {team_id}: {e}"
            ) from e
