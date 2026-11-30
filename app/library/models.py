from typing import Any

from pydantic import Field, field_validator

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


class TransferRecord(BaseCS2Model):
    """A bare transfer record, as embedded in team profiles and rosters."""

    id: int
    player_id: int | None = Field(
        default=None, description="None for some historical records"
    )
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


class Transfer(TransferRecord):
    """One transfer record from /player_transfers (player or team history)."""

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
    player_id: int | None = None
    team_id: int | None = None
    tournament_id: int
    date: str = Field(description="YYYY-MM-DD")
    title: str = Field(description="Placement, e.g. 'winner'")
    image_url: str | None = None
    image_versions: dict[str, str] | None = None
    image_data: str | None = None
    tournament: AchievementTournament


class PlayerTag(BaseCS2Model):
    id: int
    player_id: int | None = None
    team_id: int | None = None
    name: str
    slug: str


class AlternativeName(BaseCS2Model):
    id: int
    player_id: int | None = None
    team_id: int | None = None
    name: str


class Biography(BaseCS2Model):
    id: int
    player_id: int | None = None
    team_id: int | None = None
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


class BaseGeneralStats(BaseCS2Model):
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


class GeneralStats(BaseGeneralStats):
    player_id: int
    player_nickname: str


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


# --- Teams ---


class TeamSummary(Team):
    """A team search result from /filters/teams."""

    rank: int | None = None
    tshirt_image_url: str | None = None
    icon_url: str | None = None
    country_id: int | None = None
    discipline_id: int


class TeamClan(BaseCS2Model):
    """An in-game clan tag the team has played under."""

    id: int
    team_id: int
    clan_name: str
    created_at: str | None = None
    updated_at: str | None = None


class TeamPlayer(RosterPlayer):
    """A roster player as embedded in /teams/{slug}."""

    birthday: str | None = Field(default=None, description="YYYY-MM-DD")
    role: str | None = None
    twitter: str | None = None
    twitch: str | None = None
    facebook: str | None = None
    six_month_avg_rating: float | None = None
    country: Country | None = None
    player_transfers: list[TransferRecord]


class TeamProfile(TeamDetails):
    """Full team profile from /teams/{slug}."""

    rank_diff: int | None = None
    players: list[TeamPlayer]
    staff_member_participants: list[dict[str, Any]]
    from_transfers: list[TransferRecord]
    team_clans: list[TeamClan]
    alternative_names: list[AlternativeName]
    achievements: list[Achievement]
    country: Country | None = None
    tags: list[PlayerTag]
    localized_teams_records: list[Biography]


class MatchTournament(BaseCS2Model):
    """Tournament as nested in a match. Each match scope embeds a different subset."""

    id: int
    image_url: str | None = None
    slug: str | None = None
    name: str | None = None
    status: str | None = None
    prize: int | None = None
    tier: str | None = None
    tier_rank: int | None = None
    last_match_date: str | None = None
    # match details (tournament_deep) only
    description: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    event_type: str | None = None
    parsing_allowed: bool | None = None


class MatchGame(BaseCS2Model):
    """One map of a match. Unplayed games only carry id and number."""

    id: int
    number: int
    map_name: str | None = None
    begin_at: str | None = None
    state: str | None = None
    status: str | None = None
    rounds_count: int | None = None
    match_id: int | None = None
    game_version: int | None = None
    winner_clan_score: int | None = None
    loser_clan_score: int | None = None
    winner_clan_name: str | None = None
    loser_clan_name: str | None = None
    winner_team_clan: dict[str, Any] | None = Field(
        default=None,
        description="Finished: {'team': {'id': ...}}; live adds clan_name, team_id",
    )
    loser_team_clan: dict[str, Any] | None = None


class AIPrediction(BaseCS2Model):
    prediction_team1_score: int
    prediction_team2_score: int
    prediction_winner_team_id: int
    prediction_scores_data: dict[str, Any]


class Match(BaseCS2Model):
    """A match from /matches. Each scope (widget-map-pool, widget-matches) returns a different subset.

    team1/team2 are None while the opponent is still TBD.
    """

    id: int
    slug: str
    start_date: str
    discipline_id: int
    tournament: MatchTournament
    team1: Team | None = None
    team2: Team | None = None
    games: list[MatchGame]
    match_maps: list[dict[str, Any]] | None = None
    status: str | None = None
    parsed_status: str | None = None
    team1_id: int | None = None
    team2_id: int | None = None
    team1_score: int | None = None
    team2_score: int | None = None
    winner_team_id: int | None = None
    end_date: str | None = None
    bo_type: int | None = Field(default=None, description="Best-of N")
    live_coverage: bool | None = None
    live_coverage_source: int | None = None
    stars: int | None = None
    streams: list[dict[str, Any]] | None = None
    bet_updates: dict[str, Any] | None = Field(
        default=None, description="Bookmaker odds snapshot"
    )
    ai_predictions: AIPrediction | None = Field(
        default=None, description="None when bo3.gg has no prediction"
    )

    @field_validator("ai_predictions", mode="before")
    @classmethod
    def _empty_prediction_is_none(cls, v: Any) -> Any:
        # Lower-tier matches send {} instead of null
        return v or None


class MatchTeam(TeamSummary):
    """A team as nested in match details."""

    team_clans: list[TeamClan]
    country: Country | None = None


class MatchStage(BaseCS2Model):
    id: int
    title: str
    tournament_id: int


class MatchRound(BaseCS2Model):
    """Bracket round the match belongs to."""

    id: int
    name: str
    round_index: int
    start_at: str | None = None
    stage_id: int
    bracket_type: str
    is_decider: bool
    created_at: str
    discipline_id: int


class MatchDetails(Match):
    """Full match from /matches/{slug} (show-match scope)."""

    position: int | None = Field(default=None, description="Slot within its round")
    team1: MatchTeam | None = None
    team2: MatchTeam | None = None
    loser_team_id: int | None = None
    tournament_id: int
    stage_id: int | None = None
    maps_score: list[bool] | None = Field(
        default=None, description="Per-map win flags, from team1's side"
    )
    tier: str | None = None
    tier_rank: int | None = None
    live_coverage_advantage: bool | None = None
    prev_match1_winner: bool | None = None
    prev_match2_winner: bool | None = None
    game_version: int | None = None
    team1_new_participant: bool | None = None
    team2_new_participant: bool | None = None
    vods: list[dict[str, Any]] | None = None
    round: MatchRound | None = None
    stage: MatchStage | None = None
    comments: list[dict[str, Any]] | None = None


class TeamNews(BaseCS2Model):
    """A news article from /base_news. Nested tag/mention/author objects are left untyped."""

    id: int
    slug: str
    section: int
    source: str | None = None
    news_category_id: int
    news_type_id: int | None = None
    discipline_id: int
    order: int | None = None
    time_to_read: int | None = None
    author_id: int | None = None
    pinned: bool
    likes_count: int
    status: int
    title: str
    description: str
    image: str
    title_image_url: str | None = None
    title_image_square_url: str | None = None
    locale: str
    seo_title: str | None = None
    seo_description: str | None = None
    trigger_title: str | None = None
    published_at: str
    rank: int
    created_at: str
    updated_at: str
    # ponytail: deep nested objects kept as dicts, type them when something reads them
    comments: list[dict[str, Any]]
    news_category: dict[str, Any] | None = None
    news_types: list[dict[str, Any]] | None = None
    tags: list[dict[str, Any]]
    news_mentions: list[dict[str, Any]] | None = None
    author: dict[str, Any] | None = None


class TeamGeneralStats(BaseGeneralStats):
    team_id: int
    team_name: str


class TeamAdvancedStats(BaseCS2Model):
    """Round-economy and utility breakdown from /teams/{slug}/advanced_stats."""

    team_id: int
    team_slug: str
    team_name: str
    rounds_count: int
    round_wins_count: int
    t_rounds_count: int
    t_round_wins_count: int
    ct_rounds_count: int
    ct_round_wins_count: int
    pistol_rounds_count: int
    pistol_round_wins_count: int
    overtime_rounds_count: int
    overtime_round_wins_count: int
    eco_rounds_count: int
    eco_round_wins_count: int
    force_rounds_count: int
    force_round_wins_count: int
    full_buy_rounds_count: int
    full_buy_round_wins_count: int
    full_eco_vs_full_buy_rounds_count: int
    full_eco_vs_full_buy_round_wins_count: int
    full_buy_vs_full_eco_rounds_count: int
    full_buy_vs_full_eco_round_wins_count: int
    semi_eco_vs_full_buy_rounds_count: int
    semi_eco_vs_full_buy_round_wins_count: int
    full_buy_vs_semi_eco_rounds_count: int
    full_buy_vs_semi_eco_round_wins_count: int
    same_economy_level_rounds_count: int
    same_economy_level_round_wins_count: int
    money_save: int
    money_spent: int
    bomb_plant_rounds_count: int
    bomb_plant_round_wins_count: int
    bomb_plant_fake_rounds_count: int
    bomb_plant_fake_round_wins_count: int
    bomb_defuse_rounds_count: int
    bomb_defuse_round_wins_count: int
    bomb_defuse_fake_rounds_count: int
    bomb_defuse_fake_round_wins_count: int
    target_bombed_count: int
    open_kills_sum: int
    open_kills_round_wins_count: int
    open_deaths_sum: int
    open_deaths_round_wins_count: int
    kills: int
    deaths: int
    assists: int
    flash_assists: int
    shots: int
    hits: int
    headshots: int
    trade_kills: int
    trade_deaths: int
    clutches: int
    damage_deal: int
    damage_receive: int
    grenades_damage: int
    got_grenades_damage: int
    drops_gave_value: int
    drops_got_value: int
    alive_time: str = Field(description="Upstream sends this as a numeric string")
    movement_distance: float
    avg_team_distance: float
    smoke_covered_enemies: int


class TeamStats(BaseCS2Model):
    """Aggregated stats over a date window. Either side is None when the team has no games."""

    general_stats: TeamGeneralStats | None = None
    advanced_stats: TeamAdvancedStats | None = None
