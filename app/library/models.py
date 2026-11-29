from typing import Any

from pydantic import Field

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
    """Team summary, as nested in `team_from` / `team_to` of a transfer."""

    id: int
    slug: str
    name: str
    image_url: str | None = Field(default=None, description="Team logo URL")


class Player(BaseCS2Model):
    """A player search result from /filters/players."""

    id: int
    slug: str = Field(description="URL-safe player identifier")
    nickname: str
    first_name: str | None = None
    last_name: str | None = None
    image_url: str | None = None
    status: int
    discipline_id: int
    priority: int = Field(description="Search ranking weight")
    rank: int | None = None
    team_id: int | None = None
    country_id: int | None = None
    country: Country | None = Field(
        default=None, description="Country without region (search does not embed it)"
    )


class TransferPlayer(BaseCS2Model):
    """The player as nested in a transfer record."""

    id: int
    slug: str
    nickname: str
    first_name: str | None = None
    last_name: str | None = None
    image_url: str | None = None
    is_coach: bool | None = None
    coach_status: int | None = None
    country_id: int | None = None
    country: Country | None = Field(
        default=None, description="Country with nested region"
    )


class PlayerTransfers(BaseCS2Model):
    """One transfer record from /player_transfers."""

    id: int
    player_id: int
    player_name: str
    player_country: str | None = Field(
        default=None, description="Country code, e.g. 'RU'"
    )
    is_coach: bool
    discipline_id: int
    action_date: str = Field(description="YYYY-MM-DD")
    action_type: int = Field(description="Action type (1=Signed to, 2=Released, etc.)")
    compensation: int | None = None
    source_type: int | None = None
    source_url: str | None = None
    team_from_id: int | None = None
    team_from_name: str | None = None
    team_to_id: int | None = None
    team_to_name: str | None = None
    created_at: str
    updated_at: str
    team_from: Team | None = None
    team_to: Team | None = None
    player: TransferPlayer


class RosterPlayer(BaseCS2Model):
    """A player as listed in a team roster (and the base of the full profile)."""

    id: int
    slug: str
    nickname: str
    first_name: str | None = None
    last_name: str | None = None
    status: int
    image_url: str | None = None
    country_id: int | None = None
    team_id: int | None = None
    discipline_id: int
    settings_presence: bool
    gears_presence: bool
    gallery_presence: bool
    is_coach: bool | None = None
    coach_status: int | None = None
    total_prize: float | None = None
    comments_count: int


class TeamDetails(Team):
    """The player's current team, including its roster."""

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
