from typing import Any

from pydantic import ConfigDict, Field

from app.models import BaseCS2Model


class Region(BaseCS2Model):
    id: int
    slug: str
    name: str
    flag: str | None = None
    position: int | None = None


class Country(BaseCS2Model):
    """Represents a country in the player/team data.

    Fields are populated from the CS2 API nested country object.
    The API also includes `region` as a nested object within country.
    """

    id: int
    code: str
    name: str
    region_id: int
    region: Region | None = Field(
        default=None, description="Region information (id, slug, name, flag)"
    )


class Team(BaseCS2Model):
    """Represents a CS2 team.

    This model matches the nested `team_to` and `team_from` objects
    from the player_transfers API response.
    The API also includes extra fields like `discipline_id` at top level.
    """

    # Use relaxed validation for team models since API may include extra fields
    model_config = ConfigDict(
        strict=False,
        extra="allow",
        frozen=True,
    )

    id: int = Field(alias="id", description="Team unique identifier")
    slug: str = Field(alias="slug", description="URL-safe team identifier")
    name: str = Field(alias="name", description="Team display name")
    image_url: str | None = Field(
        default=None, alias="image_url", description="Team logo URL"
    )


class Player(BaseCS2Model):
    """Represents a BO3.gg player with associated metadata.

    This model matches the nested `player` object from the player_transfers API response.
    The country field contains nested region information.
    The API also includes extra fields at top level (discipline_id, is_coach, etc.)
    """

    # Use relaxed validation for player models since API may include extra fields
    model_config = ConfigDict(
        strict=False,
        extra="allow",
        frozen=True,
    )

    id: int = Field(alias="id", description="Unique player identifier")
    slug: str = Field(alias="slug", description="URL-safe player identifier")
    nickname: str = Field(alias="nickname", description="Player's display name")
    first_name: str | None = Field(
        default=None, alias="first_name", description="First name (optional)"
    )
    last_name: str | None = Field(
        default=None, alias="last_name", description="Last name (optional)"
    )
    image_url: str | None = Field(
        default=None, alias="image_url", description="Player profile image URL"
    )
    is_coach: bool = Field(
        alias="is_coach", default=False, description="Whether player is a coach"
    )
    coach_status: str | None = Field(
        default=None, alias="coach_status", description="Coach status (optional)"
    )
    country_id: int | None = Field(
        default=None, alias="country_id", description="Country ID"
    )

    # Nested country object with region information
    country: Country | None = Field(
        default=None,
        description="Full country information including nested region data (name, code)",
    )


class Transfer(BaseCS2Model):
    """Represents a player transfer event.

    Fields are populated from the CS2 API player_transfers endpoint response.
    The API returns both flat fields at top level AND nested team/player objects.
    This model accepts all fields including extra ones for compatibility.
    """

    # Configure to allow extra fields (API returns more than just our schema)
    model_config = ConfigDict(
        strict=False,
        extra="allow",
        frozen=True,
    )

    # Top-level flat fields from API response
    id: int = Field(description="Transfer unique identifier")
    created_at: str | None = Field(
        default=None, description="Transfer record creation timestamp"
    )
    updated_at: str | None = Field(
        default=None, description="Transfer record update timestamp"
    )
    player_id: int = Field(description="Associated player ID")

    # Team IDs (from nested objects, also available flat)
    team_to_id: int | None = Field(
        default=None, description="Team to ID from nested object"
    )
    team_from_id: int | None = Field(
        default=None, description="Team from ID from nested object"
    )

    # Team names (from nested objects, also available flat)
    team_to_name: str | None = Field(
        default=None, description="Team to name from nested object"
    )
    team_from_name: str | None = Field(
        default=None, description="Team from name from nested object"
    )

    # Core transfer information
    action_date: str = Field(description="Date of transfer in YYYY-MM-DD format")
    action_type: int = Field(description="Action type (1=Signed to, 2=Released, etc.)")
    compensation: int | None = Field(
        default=None, description="Compensation amount (if applicable)"
    )

    # Nested objects from API response
    team_to: Team | None = Field(
        default=None,
        description="Team to with nested country data (optional)",
    )
    team_from: Team | None = Field(
        default=None,
        description="Team from with nested country data (optional)",
    )
    player: Player | None = Field(
        default=None,
        description="Player information at time of transfer",
    )

class RosterPlayer(BaseCS2Model):
    """A player as listed in a team roster (and the base of the full profile)."""

    id: int
    slug: str
    nickname: str
    first_name: str
    last_name: str
    status: int
    image_url: str | None = None
    country_id: int | None = None
    team_id: int | None = None
    discipline_id: int
    settings_presence: bool
    gears_presence: bool
    gallery_presence: bool
    is_coach: bool
    coach_status: int | None = None
    total_prize: float | None = None
    comments_count: int


class TeamDetails(Team):
    """The player's current team, including its roster."""

    model_config = BaseCS2Model.model_config

    rank: int | None = None
    acronym: str | None = None
    country_id: int | None = None
    discipline_id: int
    created_at: str
    updated_at: str
    est_date: str | None = None
    six_month_earned: int | None = None
    avg_views: int | None = None
    tshirt_image_url: str | None = None
    icon_url: str | None = None
    email: str | None = None
    facebook: str | None = None
    twitter: str | None = None
    twitch_url: str | None = None
    youtube_url: str | None = None
    instagram_url: str | None = None
    website_url: str | None = None
    gallery_presence: bool
    players: list[RosterPlayer]


class AchievementTournament(BaseCS2Model):
    id: int
    slug: str
    name: str
    tier: str
    tier_rank: int
    prize: int | None = None


class Achievement(BaseCS2Model):
    id: int
    player_id: int
    tournament_id: int
    date: str = Field(description="YYYY-MM-DD")
    title: str = Field(description="Placement, e.g. 'winner'")
    image_url: str | None = None
    image_versions: dict[str, str] | None = None
    image_data: str | None = None
    tournament: AchievementTournament


class PlayerTag(BaseCS2Model):
    id: int
    player_id: int
    name: str
    slug: str


class AlternativeName(BaseCS2Model):
    id: int
    player_id: int
    team_id: int | None = None
    name: str


class Biography(BaseCS2Model):
    id: int
    player_id: int
    title: str
    body: dict[str, Any] = Field(
        description="Editor.js document (time, blocks, version)"
    )
    locale: str
    scope: str | None = None
    created_at: str
    updated_at: str


class FAQEntry(BaseCS2Model):
    question: str
    answer: str


class PlayerFAQ(BaseCS2Model):
    id: int
    player_id: int
    body: list[FAQEntry]
    locale: str
    created_at: str
    updated_at: str


class PlayerDetails(RosterPlayer):
    """Full player profile from /players/{slug}."""

    birthday: str | None = Field(default=None, description="YYYY-MM-DD")
    role: str | None = None
    twitter: str | None = None
    twitch: str | None = None
    facebook: str | None = None
    six_month_avg_rating: float | None = None
    joined_team_at: str | None = None
    created_at: str | None = None
    updated_at: str
    team: TeamDetails | None = None
    country: Country | None = None
    alternative_names: list[AlternativeName]
    tags: list[PlayerTag]
    achievements: list[Achievement]
    localized_players_records: list[Biography]
    localized_player_faqs: list[PlayerFAQ]


# --- Player stats (/players/{slug}/general_stats, map_stats, accuracy_stats) ---


class GeneralStats(BaseCS2Model):
    player_id: int
    player_nickname: str
    games_count: int
    games_won_count: int
    games_lost_count: int
    matches_count: int
    matches_won_count: int
    matches_lost_count: int
    events_count: int
    events_won_count: int
    kills_sum: int
    deaths_sum: int
    assists_sum: int
    damage_sum: int
    rounds_count: int
    rounds_won_count: int


class MapStats(BaseCS2Model):
    map_name: str
    maps_count: int
    avg_player_rating: float
    avg_player_rating_value: float
    avg_kills: float = Field(description="Average kills per round")
    avg_damage: float = Field(description="Average damage per round")


class AccuracyStats(BaseCS2Model):
    hit_group: str = Field(description="e.g. Head, Chest; '' for unattributed hits")
    hits_sum: int
    damage_sum: int
    kills_sum: int


class PlayerStats(BaseCS2Model):
    """Aggregated stats over a date window. general_stats is None when the player has no games."""

    general_stats: GeneralStats | None = None
    map_stats: list[MapStats]
    accuracy_stats: list[AccuracyStats]
