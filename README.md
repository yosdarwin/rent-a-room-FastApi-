# Rent a Room API

A simple [FastAPI](https://fastapi.tiangolo.com/) API for browsing houses and rooms available for rent. This project was built as a FastAPI learning exercise.

## Features

- List all rooms/houses
- Get the details of a single room by ID
- Serve static files (e.g. PDFs) under `/assets`
- Automatic interactive API docs (Swagger UI & ReDoc)

## Prerequisites

- Python >= 3.14
- [uv](https://docs.astral.sh/uv/) (package manager)

## Installation

```bash
# Clone the repository
git clone <repo-url>
cd rent-a-room

# Install dependencies
uv add "fastapi[standard]"
uv sync
```

> Note: `fastapi` is not yet listed under `dependencies` in `pyproject.toml`, so it must be added with the `uv add` command above.

## Running the App

```bash
uv run uvicorn main:app --reload
```

Or with the FastAPI CLI:

```bash
uv run fastapi dev main.py
```

The server runs at `http://127.0.0.1:8000`.

In VS Code you can also use the **Python Debugger: FastAPI** launch configuration (see `.vscode/launch.json`).

## API Documentation

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Endpoints

| Method | Path          | Description                        |
| ------ | ------------- | ---------------------------------- |
| GET    | `/`           | Welcome message                    |
| GET    | `/rooms`      | List all rooms/houses              |
| GET    | `/room/{id}`  | Get a room by ID                   |
| GET    | `/assets/...` | Static files from the `assets/` dir |

### Examples

```bash
curl http://127.0.0.1:8000/rooms
```

```json
[
  { "id": 1, "name": "Cozy 2 bedrooms apartment", "bedroom": 2, "bathroom": 2 },
  { "id": 2, "name": "Amazing 3 bedrooms house", "bedroom": 3, "bathroom": 3 },
  { "id": 3, "name": "Great 1 bedroom studio", "bedroom": 1, "bathroom": 1 }
]
```

```bash
curl http://127.0.0.1:8000/room/1
```

If the ID does not exist, the API returns `404`:

```json
{ "detail": "Rooms not found" }
```

## Project Structure

```
rent-a-room/
├── main.py                  # FastAPI app entrypoint
├── pyproject.toml           # Project config & dependencies
├── uv.lock
├── .vscode/launch.json      # VS Code debug configuration
└── App/
    ├── routers/             # Endpoints (general.py, room.py)
    ├── models/              # SQLModel models (room.py)
    ├── dependencies/        # DB engine & session dependency
    └── assets/              # Static files (served at /assets)
```

## License

Personal practice project.
