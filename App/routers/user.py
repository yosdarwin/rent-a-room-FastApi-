from fastapi import APIRouter, status
from sqlalchemy.orm import selectinload
from sqlmodel import col, select

from App.dependencies.database import sessionDep
from App.dependencies.errors import USER_NOT_FOUND
from App.dependencies.user import UserDep, UserID
from App.models.booking import Booking, BookingPublic
from App.models.room import Room, RoomPublic
from App.models.user import User, UserBase, UserPublic

router = APIRouter(prefix="/user", tags=["Users"])


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=UserPublic)
async def get_users(session: sessionDep, user_payload: UserBase):
    validated_user = User.model_validate(user_payload)
    session.add(validated_user)
    await session.commit()
    await session.refresh(validated_user)
    return validated_user


@router.get("/{user_id}", response_model=UserPublic, status_code=status.HTTP_200_OK)
async def get_user_by_id(user: UserDep):
    return user


@router.get(
    "/{user_id}/bookings",
    response_model=list[BookingPublic],
    status_code=status.HTTP_200_OK,
)
async def get_booking_by_user(user_id: UserID, session: sessionDep):
    user = await session.get(User, user_id, options=[selectinload(User.bookings)])  # type: ignore
    if not user:
        raise USER_NOT_FOUND
    return user.bookings


@router.get(
    "/{user_id}/rooms", status_code=status.HTTP_200_OK, response_model=list[RoomPublic]
)
async def get_user_rooms(session: sessionDep, user: UserDep):
    statement = (
        select(Room)
        .join(Booking, col(Booking.room_id) == Room.id)
        .where(col(Booking.user_id) == user.id)
        .order_by(col(Room.id))
        .distinct()
    )
    result = await session.exec(statement)
    return result.all()
