from typing import Annotated

from fastapi import Depends, Path

from App.dependencies.database import sessionDep
from App.dependencies.errors import ROOM_NOT_FOUND
from App.models.room import Room

RoomID = Annotated[int, Path(ge=1, description="get room by id")]


async def get_room_or_404(
    session: sessionDep,
    room_id: RoomID,
):
    room = await session.get(Room, room_id)
    if not room:
        raise ROOM_NOT_FOUND
    return room


RoomDep = Annotated[Room, Depends(get_room_or_404)]
