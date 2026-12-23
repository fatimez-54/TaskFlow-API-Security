
import traceback

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse

from .database import Base, engine
from . import models
from .routes import users, tasks
from .security import APP_ENV

is_vulnerable = APP_ENV == "vulnerable"

app = FastAPI(
    title="TaskFlow API",
    version="1.0.0",
    docs_url="/docs" if is_vulnerable else None,
    redoc_url="/redoc" if is_vulnerable else None,
    openapi_url="/openapi.json" if is_vulnerable else None,
)


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)


app.include_router(users.router)
app.include_router(tasks.router)


@app.get("/")
def health():
    return {"service": "TaskFlow API", "status": "ok"}


# Debug endpoint exists ONLY in the vulnerable lab.
if is_vulnerable:
    @app.get("/debug-error")
    def debug_error():
        raise RuntimeError("Controlled TaskFlow lab exception")


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    if is_vulnerable:
        return JSONResponse(
            status_code=500,
            content={
                "detail": "Internal Server Error",
                "trace": traceback.format_exc()
            }
        )

    return JSONResponse(
        status_code=500,
        content={"detail": "Internal Server Error"}
    )

