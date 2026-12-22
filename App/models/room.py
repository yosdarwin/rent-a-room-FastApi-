from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from App.models.booking import Booking


class RoomBase(SQLModel):
    name: str = Field()
    price: float = Field()
    bedrooms: float = Field(multiple_of=0.5)
    bathrooms: float = Field(multiple_of=0.5)


class Room(RoomBase, table=True):
    __tablename__: str = "rooms"
    id: int | None = Field(default=None, primary_key=True)

    bookings: list["Booking"] = Relationship(  # noqa: UP037
        back_populates="room", passive_deletes="all"
    )


class RoomPublic(RoomBase):
    id: int


class RoomUpdate(SQLModel):
    name: str | None = None
    price: float | None = None
    bedrooms: float | None = None
    bathrooms: float | None = None
