from contextlib import asynccontextmanager
from typing import Annotated, Literal

from fastapi import Cookie, FastAPI, Header, HTTPException, Query, Response, status
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, StringConstraints, field_validator
from sqlmodel import select

from database import create_db_and_tables, sessionDep

operation_tags = [
    {"name": "Rooms", "description": "Rooms description **Bold** dan _italic_ style"},
    {"name": "Root", "description": "Root description"},
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield


app = FastAPI(
    lifespan=lifespan,
    title="Rent a Room API",
    description="Book a stay in house or room",
    version="1.0.0",
    contact={"name": "Yosdarwin", "email": "yosdarwin@example.com"},
    openapi_tags=operation_tags,
)

app.mount("/assets", StaticFiles(directory="src/rent_a_room/assets"))

apartment = {
    "id": 1,
    "name": "Cozy 2 bedrooms apartment",
    "price": 300,
    "bedroom": 2,
    "bathroom": 2,
}
house = {
    "id": 2,
    "name": "Amazing 3 bedrooms house",
    "price": 200,
    "bedroom": 3,
    "bathroom": 3,
}
studio = {
    "id": 3,
    "name": "Great 1 bedroom studio",
    "price": 100,
    "bedroom": 1,
    "bathroom": 1,
}


class AppCookies(BaseModel):
    theme: Literal["dark", "light"] = "dark"
    lang: Literal["en", "id"] = "en"


class AppHeaders(BaseModel):
    user_agent: str | None


class roomsQueryParam(BaseModel):
    max_price: int | None = Field(
        default=None, ge=5, le=100, examples=[100, 1000, 10_000]
    )
    search: Annotated[str | None, StringConstraints(to_lower=True)] = Field(
        default=None,
        min_length=3,
        max_length=10,
        title="Search term",
        description="Type your keyword",
        examples=["bedrooms", "house", "studio"],
    )

    @field_validator("search")
    @classmethod
    def return_if_funny(cls, search: str) -> str:
        if "lol" in search:
            raise ValueError("Ini tidak lucu bro")
        return search


@app.get("/", status_code=status.HTTP_200_OK, tags=["Root"])
def root(
    app_cookie: Annotated[AppCookies, Cookie()],
    app_header: Annotated[AppHeaders, Header()],
    session: sessionDep,
):
    db_result = session.exec(select(5)).one()
    greetings = {"en": "Welcome to", "id": "Selamat Datang ke"}
    greeting = greetings.get(app_cookie.lang or "en")
    return {
        "message": f"{greeting} rent a room",
        "user-agent": app_header.user_agent,
        "db_result": db_result,
    }


@app.get(
    "/rooms",
    status_code=status.HTTP_200_OK,
    tags=["Rooms"],
    summary="List of all rooms",
    description="Return all rooms by filtering max price and search term",
    response_description="response data object contain all rooms based on fitering max price and search term",
)
def get_rooms(params: Annotated[roomsQueryParam, Query()]):
    rooms = [apartment, house, studio]
    if params.max_price:
        rooms = [room for room in rooms if room["price"] <= params.max_price]
    if params.search:
        rooms = [room for room in rooms if params.search in room["name"].lower()]

    return rooms


def do_something():
    print("random stuff")
    print("Do Something")


@app.get(
    "/room/mansion", status_code=status.HTTP_200_OK, tags=["Rooms"], deprecated=True
)
def get_room_mansion(id: int):
    for room in [apartment, house, studio]:
        if room["id"] == id:
            do_something()
            return room

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rooms not found")


@app.get("/room/{id}", status_code=status.HTTP_200_OK, tags=["Rooms"])
def get_room(id: int):
    for room in [apartment, house, studio]:
        if room["id"] == id:
            do_something()
            return room

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rooms not found")


@app.get("/preferences", status_code=status.HTTP_200_OK)
def set_preferences(response: Response):
    app_cookie = AppCookies()

    response.set_cookie(key="theme", value=app_cookie.theme)
    response.set_cookie(key="lang", value=app_cookie.lang)
    return {"message": "Preferences updated"}
