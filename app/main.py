import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.routes import player
from app.library.exceptions import PlayerAPIError

logger = logging.getLogger(__name__)

app = FastAPI()

app.include_router(player.router)


@app.exception_handler(PlayerAPIError)
async def player_api_error_handler(
    request: Request, exc: PlayerAPIError
) -> JSONResponse:
    if exc.status_code == 404:
        return JSONResponse(status_code=404, content={"detail": "Player not found"})
    # Upstream failed, was unreachable, or returned data that broke our models.
    logger.error("Upstream error on %s: %s", request.url.path, exc.message)
    return JSONResponse(status_code=502, content={"detail": exc.message})


@app.get("/health")
def read_root():
    return {"message": "Server working as expected."}
