"""FastAPI application for Senate Bot Administrator."""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import db
from seed_schemes import seed_schemes
from routers import chat, schemes, permits, upload


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure MongoDB indices or DB existence if needed
    await seed_schemes()
    yield
    # shutdown if needed


app = FastAPI(title="Senate Bot API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router, prefix="/api", tags=["chat"])
app.include_router(schemes.router, prefix="/api", tags=["schemes"])
app.include_router(permits.router, prefix="/api", tags=["permits"])
app.include_router(upload.router, prefix="/api", tags=["upload"])


@app.get("/")
def root():
    return {"service": "Senate Bot Administrator", "docs": "/docs"}
