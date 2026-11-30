from datetime import UTC, datetime, timedelta
from typing import Any

from cs2api import CS2

from app.library.exceptions import LiveSnapshotAPIError, MatchAPIError
from app.library.models import Match, MatchDetails

# Shared by every /matches list call (the widget-matches scope)
MATCH_LIST_PARAMS = {
    "scope": "widget-matches",
    "page[offset]": "0",
    "filter[matches.discipline_id][eq]": "1",
    "with": "teams,tournament,ai_predictions,games,streams",
}


class CS2Match:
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

    async def _list_matches(self, params: dict[str, str]) -> list[Match]:
        match_data = await self._client._api._make_request(
            "/matches", {**MATCH_LIST_PARAMS, **params}
        )
        return [Match.model_validate(m) for m in match_data["results"]]

    async def live_matches(self) -> list[Match]:
        """Matches currently in progress, top tier first."""
        try:
            match_data = await self._client.get_live_matches()
            return [Match.model_validate(m) for m in match_data["results"]]
        except Exception as e:
            raise MatchAPIError(f"Failed to query live matches: {e}") from e

    async def finished_matches(self, limit: int = 100) -> list[Match]:
        """Most recently finished matches across all tiers, newest first."""
        # cs2api.finished sorts by tier_rank first, so it only ever returns tier-1
        # matches (about a month of them), not the latest results.
        try:
            return await self._list_matches(
                {
                    "page[limit]": str(limit),
                    "sort": "-start_date",
                    "filter[matches.status][in]": "finished",
                }
            )
        except Exception as e:
            raise MatchAPIError(f"Failed to query finished matches: {e}") from e

    async def todays_matches(self) -> list[Match]:
        """Every match starting today (UTC): finished, live and upcoming, top tier first."""
        # cs2api.get_todays_matches only asks for status=upcoming, so it drops
        # everything that has already started, and uses local time, not UTC.
        today = datetime.now(UTC).date()
        try:
            return await self._list_matches(
                {
                    "page[limit]": "100",
                    "sort": "tier_rank,-start_date",
                    "filter[matches.status][in]": "upcoming,current,finished",
                    "filter[matches.start_date][gt]": today.isoformat(),
                    "filter[matches.start_date][lt]": (
                        today + timedelta(days=1)
                    ).isoformat(),
                }
            )
        except Exception as e:
            raise MatchAPIError(f"Failed to query today's matches: {e}") from e

    async def match_details(self, slug: str) -> MatchDetails:
        try:
            return MatchDetails.model_validate(
                await self._client.get_match_details(slug)
            )
        except Exception as e:
            raise MatchAPIError(
                f"Failed to query details for match '{slug}': {e}"
            ) from e

    async def live_snapshot(self, match_id: int) -> dict[str, Any]:
        """Latest live-coverage snapshot. Upstream 404s unless the match is live with coverage."""
        # ponytail: untyped until we capture a real snapshot to model it from
        try:
            return await self._client.get_live_match_snapshot(match_id)
        except Exception as e:
            raise LiveSnapshotAPIError(
                f"Failed to query live snapshot for match {match_id}: {e}"
            ) from e
