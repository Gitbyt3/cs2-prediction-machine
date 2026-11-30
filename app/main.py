import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.routes import match, player, team
from app.library.exceptions import CS2APIError

logger = logging.getLogger(__name__)

app = FastAPI()

app.include_router(player.router)
app.include_router(team.router)
app.include_router(match.router)


@app.exception_handler(CS2APIError)
async def cs2_api_error_handler(request: Request, exc: CS2APIError) -> JSONResponse:
    if exc.status_code == 404:
        return JSONResponse(
            status_code=404, content={"detail": f"{exc.resource} not found"}
        )
    # Upstream failed, was unreachable, or returned data that broke our models.
    logger.error("Upstream error on %s: %s", request.url.path, exc.message)
    return JSONResponse(status_code=502, content={"detail": exc.message})


@app.get("/health")
def read_root():
    return {"message": "Server working as expected."}
