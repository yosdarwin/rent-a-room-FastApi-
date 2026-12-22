from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Request
from fastapi.staticfiles import StaticFiles

from App.dependencies.database import create_db_and_tables
from App.routers import booking, general, room, user

operation_tags = [
    {"name": "Rooms", "description": "Rooms description **Bold** dan _italic_ style"},
    {"name": "Root", "description": "Root description"},
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_tables()
    yield


def record_log(request: Request):
    print(f"{request.method} / {request.url.path}")


app = FastAPI(
    lifespan=lifespan,
    dependencies=[Depends(record_log)],
    title="Rent a Room API",
    description="Book a stay in house or room",
    version="1.0.0",
    contact={"name": "Yosdarwin", "email": "yosdarwin@example.com"},
    openapi_tags=operation_tags,
)
app.include_router(general.router)
app.include_router(room.router)
app.include_router(booking.router)
app.include_router(user.router)

app.mount("/assets", StaticFiles(directory="App/assets"))
