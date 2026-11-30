"""Application entry point and wiring."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from .routers import tasks
from .storage import TaskNotFoundError, TaskStore


def create_app() -> FastAPI:
    """Build and configure the FastAPI application."""
    app = FastAPI(
        title="Task Manager API",
        description="REST API for managing tasks.",
        version="1.0.0",
    )
    app.state.store = TaskStore()
    _register_exception_handlers(app)
    app.include_router(tasks.router)
    return app


def _register_exception_handlers(app: FastAPI) -> None:
    """Translate domain errors into consistent JSON error responses."""

    @app.exception_handler(TaskNotFoundError)
    async def task_not_found_handler(
        request: Request, exc: TaskNotFoundError
    ) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": str(exc)})


app = create_app()
