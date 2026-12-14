from fastapi import FastAPI, HTTPException, status
from fastapi.staticfiles import StaticFiles

app = FastAPI(
    title="Rent a Room API",
    description="Book a stay in house or room",
    version="1.0.0",
    contact={"name": "Yosdarwin", "email": "yosdarwin@example.com"},
)

app.mount("/assets", StaticFiles(directory="src/rent_a_room/assets"))

apartment = {
    "id": 1,
    "name": "Cozy 2 bedrooms apartment",
    "bedroom": 2,
    "bathroom": 2,
}
house = {"id": 2, "name": "Amazing 3 bedrooms house", "bedroom": 3, "bathroom": 3}
studio = {"id": 3, "name": "Great 1 bedroom studio", "bedroom": 1, "bathroom": 1}


@app.get("/", status_code=status.HTTP_200_OK)
def root():

    return {"message": "Welcome to rent a room"}


@app.get("/rooms", status_code=status.HTTP_200_OK)
def get_rooms():
    return [apartment, house, studio]


def do_something():
    print("random stuff")
    print("Do Something")


@app.get("/room/{id}", status_code=status.HTTP_200_OK)
def get_room(id: int):
    for room in [apartment, house, studio]:
        if room["id"] == id:
            do_something()
            return room

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rooms not found")
