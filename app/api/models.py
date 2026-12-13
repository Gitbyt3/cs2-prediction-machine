from typing import Any

from pydantic import Field

from app.library import (
    Match,
    MatchDetails,
    Player,
    PlayerDetails,
    PlayerStats,
    TeamNews,
    TeamProfile,
    TeamStats,
    TeamSummary,
    Transfer,
)
from app.models import BaseCS2Model


class PlayerRequest(BaseCS2Model):
    """API request model for querying player data."""

    name: str


class PlayerResponse(BaseCS2Model):
    """API response model containing validated player data.

    Contains a list of Player models with all fields from the CS2 API,
    including nested country information.
    """

    data: list[Player]


class TransferRequest(BaseCS2Model):
    """API request model for querying player transfers.

    Args:
        player_id: The unique identifier of the player to get transfer history for.
        limit: Maximum number of transfer records to retrieve (default: 10).
    """

    player_id: int = Field(description="Unique player ID from BO3.gg API")
    limit: int = Field(default=10, description="Maximum number of transfers to return")


class TransferResponse(BaseCS2Model):
    """API response model containing validated transfer data (player or team).

    Contains a list of Transfer models with all fields from the CS2 API,
    including nested team information (both `team_from` and `team_to`) with
    their IDs, names, slugs, and nested country data.
    """

    data: list[Transfer]


class PlayerMatchesRequest(BaseCS2Model):
    """API request model for a player's matches."""

    player_id: int = Field(description="Unique player ID from BO3.gg API")
    limit: int = Field(default=100, gt=0, description="Maximum number of matches")


class PlayerDetailsRequest(BaseCS2Model):
    """API request model for a player's full profile."""

    slug: str = Field(
        min_length=1, description="URL-safe player identifier, e.g. 'donk'"
    )


class PlayerDetailsResponse(BaseCS2Model):
    """API response model containing the player's validated profile."""

    data: PlayerDetails


class PlayerStatsRequest(BaseCS2Model):
    """API request model for a player's aggregated stats."""

    slug: str = Field(
        min_length=1, description="URL-safe player identifier, e.g. 'donk'"
    )
    days: int = Field(default=180, gt=0, description="Look-back window in days")


class PlayerStatsResponse(BaseCS2Model):
    """API response model containing the player's validated stats."""

    data: PlayerStats


class TeamRequest(BaseCS2Model):
    """API request model for searching teams by name."""

    name: str
    limit: int = Field(default=4, gt=0, description="Maximum number of teams to return")


class TeamResponse(BaseCS2Model):
    data: list[TeamSummary]


class TeamMatchesRequest(BaseCS2Model):
    """API request model for a team's finished matches."""

    team_id: int = Field(description="Unique team ID from BO3.gg API")
    limit: int = Field(default=50, gt=0, description="Maximum number of matches")
    days: int = Field(default=180, gt=0, description="Look-back window in days")


class TeamUpcomingMatchesRequest(BaseCS2Model):
    """API request model for a team's upcoming and live matches."""

    team_id: int = Field(description="Unique team ID from BO3.gg API")
    limit: int = Field(default=100, gt=0, description="Maximum number of matches")


class MatchesResponse(BaseCS2Model):
    """A list of matches (team, live, finished or today's)."""

    data: list[Match]


class TeamNewsRequest(BaseCS2Model):
    slug: str = Field(
        min_length=1, description="URL-safe team identifier, e.g. 'vitality'"
    )
    limit: int = Field(default=5, gt=0, description="Maximum number of articles")


class TeamNewsResponse(BaseCS2Model):
    data: list[TeamNews]


class TeamStatsRequest(BaseCS2Model):
    slug: str = Field(
        min_length=1, description="URL-safe team identifier, e.g. 'vitality'"
    )
    days: int = Field(default=180, gt=0, description="Look-back window in days")


class TeamStatsResponse(BaseCS2Model):
    data: TeamStats


class TeamDetailsRequest(BaseCS2Model):
    slug: str = Field(
        min_length=1, description="URL-safe team identifier, e.g. 'vitality'"
    )


class TeamDetailsResponse(BaseCS2Model):
    data: TeamProfile


class TeamTransferRequest(BaseCS2Model):
    team_id: int = Field(description="Unique team ID from BO3.gg API")
    limit: int = Field(default=10, gt=0, description="Maximum number of transfers")


class FinishedMatchesRequest(BaseCS2Model):
    limit: int = Field(default=100, gt=0, description="Maximum number of matches")


class MatchDetailsRequest(BaseCS2Model):
    slug: str = Field(
        min_length=1,
        description="URL-safe match identifier, e.g. 'astralis-vs-the-mongolz-30-11-2026'",
    )


class MatchDetailsResponse(BaseCS2Model):
    data: MatchDetails


class LiveSnapshotRequest(BaseCS2Model):
    match_id: int = Field(description="Unique match ID from BO3.gg API")


class LiveSnapshotResponse(BaseCS2Model):
    """Raw live-coverage snapshot; untyped until a real one is captured."""

    data: dict[str, Any]
