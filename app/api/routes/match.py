from fastapi import APIRouter

from app.api.models import (
    FinishedMatchesRequest,
    LiveSnapshotRequest,
    LiveSnapshotResponse,
    MatchDetailsRequest,
    MatchDetailsResponse,
    MatchesResponse,
)
from app.library.match import CS2Match

router = APIRouter(prefix="/match", tags=["match"])


@router.get("/live", response_model=MatchesResponse)
async def get_live_matches() -> MatchesResponse:
    async with CS2Match() as match:
        result = await match.live_matches()
    return MatchesResponse(data=result)


@router.get("/today", response_model=MatchesResponse)
async def get_todays_matches() -> MatchesResponse:
    async with CS2Match() as match:
        result = await match.todays_matches()
    return MatchesResponse(data=result)


@router.post("/finished", response_model=MatchesResponse)
async def get_finished_matches(request: FinishedMatchesRequest) -> MatchesResponse:
    async with CS2Match() as match:
        result = await match.finished_matches(request.limit)
    return MatchesResponse(data=result)


@router.post("/details", response_model=MatchDetailsResponse)
async def get_match_details(request: MatchDetailsRequest) -> MatchDetailsResponse:
    async with CS2Match() as match:
        result = await match.match_details(request.slug)
    return MatchDetailsResponse(data=result)


@router.post("/live/snapshot", response_model=LiveSnapshotResponse)
async def get_live_snapshot(request: LiveSnapshotRequest) -> LiveSnapshotResponse:
    async with CS2Match() as match:
        result = await match.live_snapshot(request.match_id)
    return LiveSnapshotResponse(data=result)
