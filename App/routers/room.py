from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    Query,
    status,
)
from pydantic import AwareDatetime, BaseModel, Field, StringConstraints, field_validator
from sqlmodel import col, exists, func, select

from App.dependencies.database import sessionDep
from App.dependencies.errors import APP_UNDER_MAINTENANCE
from App.dependencies.rooms import RoomDep
from App.models.booking import Booking
from App.models.room import Room, RoomBase, RoomPublic, RoomUpdate

router = APIRouter(prefix="/rooms", tags=["Rooms"])


class roomsQueryParam(BaseModel):
    max_price: int | None = Field(
        default=None, ge=5, le=500, examples=[100, 1000, 10_000]
    )
    search: Annotated[str | None, StringConstraints(to_lower=True)] = Field(
        default=None,
        min_length=3,
        max_length=10,
        title="Search term",
        description="Type your keyword",
        examples=["bedrooms", "house", "studio"],
    )
    limit: int = Field(default=10, ge=1)
    offset: int = Field(default=0, ge=0)

    @field_validator("search")
    @classmethod
    def return_if_funny(cls, search: str) -> str:
        if "lol" in search:
            raise ValueError("Ini tidak lucu bro")
        return search


MAINTENANCE_MODE = False


def check_maintenance_mode():
    if MAINTENANCE_MODE:
        raise APP_UNDER_MAINTENANCE


@router.get(
    "/",
    status_code=status.HTTP_200_OK,
    summary="List of all rooms",
    description="Return all rooms by filtering max price and search term",
    response_model=list[RoomPublic],
    response_description="response data object contain all rooms based on fitering max price and search term",
)
async def get_rooms(session: sessionDep, params: Annotated[roomsQueryParam, Query()]):
    statement = select(Room)

    if params.max_price:
        statement = statement.where(Room.price <= params.max_price)
    if params.search:
        statement = statement.where(col(Room.name).ilike(f"%{params.search}%"))
    statement = (
        statement.limit(params.limit).offset(params.offset).order_by(col(Room.id))
    )
    return (await session.exec(statement)).all()


@router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    response_model=RoomPublic,
    dependencies=[Depends(check_maintenance_mode)],
)
async def add_room(session: sessionDep, room: RoomBase):
    validated_room = Room.model_validate(room)
    session.add(validated_room)
    await session.commit()
    await session.refresh(validated_room)
    return validated_room


@router.get("/booked", status_code=status.HTTP_200_OK, response_model=list[RoomPublic])
async def booked_room(session: sessionDep):
    room_has_booked = exists().where(col(Booking.room_id) == Room.id)
    statement = select(Room).where(room_has_booked)
    result = await session.exec(statement)
    rooms = result.all()
    return rooms


@router.get(
    "/unbooked", status_code=status.HTTP_200_OK, response_model=list[RoomPublic]
)
async def unbooked_room(session: sessionDep):
    room_does_not_have_booked = ~exists().where(col(Booking.room_id) == Room.id)
    statement = select(Room).where(room_does_not_have_booked)
    result = await session.exec(statement)
    rooms = result.all()
    return rooms


class RoomWithBookingCount(RoomPublic):
    booking_count: int


@router.get(
    "/room-stats",
    status_code=status.HTTP_200_OK,
    response_model=list[RoomWithBookingCount],
)
async def get_room_stats(session: sessionDep):
    statement = (
        select(Room, func.count(col(Booking.id).label("Booking_count")))
        .outerjoin(Booking, col(Booking.room_id) == col(Room.id))
        .group_by(col(Room.id))
        .order_by(col(Room.id))
    )
    result = await session.exec(statement)
    data = result.all()
    return [
        RoomWithBookingCount(**room.model_dump(), booking_count=booking_count)
        for room, booking_count in data
    ]


@router.get(
    "/booked-between", status_code=status.HTTP_200_OK, response_model=list[RoomPublic]
)
async def get_booked_between(
    session: sessionDep, start_date: AwareDatetime, end_date: AwareDatetime
):
    statement = (
        select(Room)
        .join(Booking)
        .where(col(Booking.check_in) >= start_date)
        .where(col(Booking.check_out) <= end_date)
        .order_by(col(Room.id))
        .distinct()
    )
    result = await session.exec(statement)
    return result.all()


@router.get(
    "/{room_id}",
    status_code=status.HTTP_200_OK,
    response_model=RoomPublic,
)
async def get_room(room: RoomDep):
    return room


@router.patch(
    "/{room_id}",
    status_code=status.HTTP_200_OK,
    response_model=RoomPublic,
)
async def update_room(session: sessionDep, room: RoomDep, room_payload: RoomUpdate):
    room_dump = room_payload.model_dump(exclude_unset=True)
    room.sqlmodel_update(room_dump)
    session.add(room)
    await session.commit()
    await session.refresh(room)
    return room


@router.delete(
    "/{room_id}",
    status_code=status.HTTP_200_OK,
    response_model=RoomPublic,
    tags=["Rooms"],
)
async def delete_room(session: sessionDep, room: RoomDep):
    await session.delete(room)
    await session.commit()
    return room
