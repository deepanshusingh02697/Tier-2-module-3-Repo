from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.exceptions import TaskNotFoundError
from app.routes.tasks import router as tasks_router

app = FastAPI(
    title="Task Management API",
    description="A simple REST API for managing tasks.",
    version="1.0.0",
)


@app.exception_handler(TaskNotFoundError)
async def task_not_found_handler(request: Request, exc: TaskNotFoundError) -> JSONResponse:
    """Convert domain not-found errors into HTTP 404 responses."""
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.get("/health", tags=["health"], summary="Health check")
def health_check() -> dict[str, str]:
    """Return service health status."""
    return {"status": "ok"}


app.include_router(tasks_router)
