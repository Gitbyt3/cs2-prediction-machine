from pydantic import Field

from app.library import Player, PlayerDetails, PlayerStats, PlayerTransfers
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
    """API response model containing validated transfer data.

    Contains a list of PlayerTransfers models with all fields from the CS2 API,
    including nested team information (both `team_from` and `team_to`) with
    their IDs, names, slugs, and nested country data.
    """

    data: list[PlayerTransfers]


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
