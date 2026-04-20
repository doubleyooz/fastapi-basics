from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from src.env import CLIENT
from src.models.speeches import controller as speeches_controller
# from src.models.users import controller as users_controller

# Lifespan event handler to manage database lifecycle
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize database and set app.state.db
    # app.state.db = Database()
    # os.makedirs(UPLOAD_DIR, exist_ok=True)
    # await app.state.db.init_db()
    yield
    # Shutdown: Close database connections
    # await app.state.db.close()
    CORSMiddleware
origins = [
    CLIENT,
]


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(speeches_controller.router)

@app.get("/")
def read_root():
    return {"Hello": "World"}