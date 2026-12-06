from pathlib import Path
import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from config import check_proxy_configuration, get_settings
from routers import (
    achievement,
    activity,
    admin,
    auth,
    exam,
    health,
    leaderboard,
    learning_track,
    email,
    email_delivery,
    lesson,
    profile,
    project,
    realm,
)
logger = logging.getLogger(__name__)
settings = get_settings()

check_proxy_configuration(settings)

logger.info(
    "Modo Up API starting: environment=%s algorithm=%s token_expiry_minutes=%s",
    settings.ENVIRONMENT,
    settings.ALGORITHM,
    settings.ACCESS_TOKEN_EXPIRE_MINUTES,
)

app = FastAPI(
    title="Modo Up API",
    description="MODO UP Backend API",
    version="1.0.0",
    telemetry={
        "tracing": False,
        "metrics": False,
        "logs": False,
    }
)
allowed_origins = [
    "https://modoup.vercel.app",
    "https://modoup-frontend.vercel.app",
    "http://localhost:5176",
    "http://127.0.0.1:5176",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]


allowed_origins = list(dict.fromkeys([
    *allowed_origins,
    *settings.cors_origins,
]))


@app.middleware("http")
async def catch_unhandled_errors(request: Request, call_next):
    try:
        return await call_next(request)

    except Exception:
        logger.exception(
            "Unhandled error while serving %s %s",
            request.method,
            request.url.path,
        )

        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"},
        )


app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_origin_regex=settings.cors_origin_regex,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept"],
    max_age=600,
)
app.include_router(auth.router)
app.include_router(realm.router)
app.include_router(email.router)
app.include_router(email_delivery.router)
app.include_router(health.router)
app.include_router(lesson.router)
app.include_router(profile.router)
app.include_router(activity.router)
app.include_router(leaderboard.router)
app.include_router(learning_track.router)
app.include_router(project.router)
app.include_router(exam.track_router)
app.include_router(exam.router)
app.include_router(achievement.router)
app.include_router(admin.router)

MEDIA_DIR = Path(__file__).resolve().parent / "static" / "media"
MEDIA_DIR.mkdir(parents=True, exist_ok=True)

app.mount("/media", StaticFiles(directory=MEDIA_DIR), name="media")
@app.get("/")
def root():
    return {"message": "Welcome to Modo Up API"}
