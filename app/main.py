from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.db import Base, engine
from app.routers import equipment


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="Health Index", version="0.1.0", lifespan=lifespan)
app.include_router(equipment.router)


@app.get("/health", tags=["system"])
def service_health():
    return {"status": "ok"}
