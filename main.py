
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import get_settings
from routers import auth, realm, lesson, profile, activity, leaderboard

settings = get_settings()

app = FastAPI()

# Allowed origins come from settings so the deployed frontend can be added
# without editing code.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(realm.router)
app.include_router(lesson.router)
app.include_router(profile.router)
app.include_router(activity.router)
app.include_router(leaderboard.router)


@app.get("/")
def root():
    return {"message": "Welcome to Modo Up API"}
