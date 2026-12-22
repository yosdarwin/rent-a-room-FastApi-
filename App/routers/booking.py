from typing import Annotated

from fastapi import APIRouter, Path, status
from sqlalchemy.orm import joinedload

from App.dependencies.database import sessionDep
from App.dependencies.errors import BOOKING_NOT_FOUND, ROOM_NOT_FOUND, USER_NOT_FOUND
from App.models.booking import Booking, BookingBase, BookingPublic
from App.models.room import Room
from App.models.user import User
from App.schemas.responses import BookingWithDetail

router = APIRouter(prefix="/bookings", tags=["Bookings"])


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=BookingPublic)
async def add_booking(session: sessionDep, booking: BookingBase):
    room = await session.get(Room, booking.room_id)
    if not room:
        raise ROOM_NOT_FOUND

    user = await session.get(User, booking.user_id)

    if not user:
        raise USER_NOT_FOUND

    validated_room = Booking.model_validate(booking)
    session.add(validated_room)
    await session.commit()
    await session.refresh(validated_room)
    return validated_room


@router.get(
    "/{booking_id}", response_model=BookingWithDetail, status_code=status.HTTP_200_OK
)
async def get_booking_by_id(
    session: sessionDep, booking_id: Annotated[int, Path(ge=1)]
):
    booking = await session.get(
        Booking,
        booking_id,
        options=[joinedload(Booking.room), joinedload(Booking.user)],  # type: ignore
    )
    if not booking:
        raise BOOKING_NOT_FOUND
    return booking
