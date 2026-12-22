from App.models.booking import BookingPublic
from App.models.room import RoomPublic
from App.models.user import UserPublic


class BookingWithDetail(BookingPublic):
    room: RoomPublic | None
    user: UserPublic
