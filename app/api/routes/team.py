from fastapi import APIRouter

from app.api.models import (
    TeamDetailsRequest,
    TeamDetailsResponse,
    TeamMatchesRequest,
    TeamMatchesResponse,
    TeamNewsRequest,
    TeamNewsResponse,
    TeamRequest,
    TeamResponse,
    TeamStatsRequest,
    TeamStatsResponse,
    TeamTransferRequest,
    TeamUpcomingMatchesRequest,
    TransferResponse,
)
from app.library.team import CS2Team

router = APIRouter(prefix="/team", tags=["team"])


@router.post("", response_model=TeamResponse)
async def get_teams(request: TeamRequest) -> TeamResponse:
    async with CS2Team() as team:
        result = await team.query_team(request.name, request.limit)
    return TeamResponse(data=result)


@router.post("/matches", response_model=TeamMatchesResponse)
async def get_team_matches(request: TeamMatchesRequest) -> TeamMatchesResponse:
    async with CS2Team() as team:
        result = await team.team_matches(request.team_id, request.limit, request.days)
    return TeamMatchesResponse(data=result)


@router.post("/matches/upcoming", response_model=TeamMatchesResponse)
async def get_team_upcoming_matches(
    request: TeamUpcomingMatchesRequest,
) -> TeamMatchesResponse:
    async with CS2Team() as team:
        result = await team.team_upcoming_matches(request.team_id, request.limit)
    return TeamMatchesResponse(data=result)


@router.post("/news", response_model=TeamNewsResponse)
async def get_team_news(request: TeamNewsRequest) -> TeamNewsResponse:
    async with CS2Team() as team:
        result = await team.team_news(request.slug, request.limit)
    return TeamNewsResponse(data=result)


@router.post("/stats", response_model=TeamStatsResponse)
async def get_team_stats(request: TeamStatsRequest) -> TeamStatsResponse:
    async with CS2Team() as team:
        result = await team.team_stats(request.slug, request.days)
    return TeamStatsResponse(data=result)


@router.post("/details", response_model=TeamDetailsResponse)
async def get_team_details(request: TeamDetailsRequest) -> TeamDetailsResponse:
    async with CS2Team() as team:
        result = await team.team_details(request.slug)
    return TeamDetailsResponse(data=result)


@router.post("/transfers", response_model=TransferResponse)
async def get_team_transfers(request: TeamTransferRequest) -> TransferResponse:
    async with CS2Team() as team:
        result = await team.team_transfers(request.team_id, request.limit)
    return TransferResponse(data=result)
