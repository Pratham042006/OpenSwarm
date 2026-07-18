from contextlib import asynccontextmanager

from fastapi import status
from fastapi.responses import PlainTextResponse
from swarm_debug import debug
from typeguard import typechecked

from backend.config.Apps import SubApp


@asynccontextmanager
async def health_lifespan():
    debug("health_lifespan START")
    yield
    debug("health_lifespan END")


health = SubApp("health", health_lifespan)

# Health check endpoints


@health.router.get("/check")
@typechecked
async def check() -> PlainTextResponse:
    debug("Health check successful")
    # Plain text keeps AWS ALB health checks compatible with content length handling.
    return PlainTextResponse(
        content="OK",
        status_code=status.HTTP_200_OK,
        headers={"Content-Type": "text/plain", "Content-Length": "2"},
    )
