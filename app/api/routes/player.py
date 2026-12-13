from fastapi import APIRouter

from app.api.models import (
    MatchesResponse,
    PlayerDetailsRequest,
    PlayerDetailsResponse,
    PlayerMatchesRequest,
    PlayerRequest,
    PlayerResponse,
    PlayerStatsRequest,
    PlayerStatsResponse,
    TransferRequest,
    TransferResponse,
)
from app.library.player import CS2Player

router = APIRouter(prefix="/player", tags=["player"])


@router.post("", response_model=PlayerResponse)
async def search_players(request: PlayerRequest) -> PlayerResponse:
    async with CS2Player() as player:
        result = await player.query_player(request.name)
    return PlayerResponse(data=result)


@router.post("/matches", response_model=MatchesResponse)
async def get_player_matches(request: PlayerMatchesRequest) -> MatchesResponse:
    async with CS2Player() as player:
        result = await player.player_matches(request.player_id, request.limit)
    return MatchesResponse(data=result)


@router.post("/transfers", response_model=TransferResponse)
async def get_player_transfers(request: TransferRequest) -> TransferResponse:
    async with CS2Player() as player:
        result = await player.player_transfers(request.player_id, request.limit)
    return TransferResponse(data=result)


@router.post("/details", response_model=PlayerDetailsResponse)
async def get_player_details(request: PlayerDetailsRequest) -> PlayerDetailsResponse:
    async with CS2Player() as player:
        result = await player.player_details(request.slug)
    return PlayerDetailsResponse(data=result)


@router.post("/stats", response_model=PlayerStatsResponse)
async def get_player_stats(request: PlayerStatsRequest) -> PlayerStatsResponse:
    async with CS2Player() as player:
        result = await player.player_stats(request.slug, request.days)
    return PlayerStatsResponse(data=result)
