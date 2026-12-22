from typing import Annotated, Literal

from fastapi import APIRouter, Cookie, Header, Response, status
from pydantic import BaseModel
from sqlmodel import select

from App.dependencies.database import sessionDep

router = APIRouter()


class AppCookies(BaseModel):
    theme: Literal["dark", "light"] = "dark"
    lang: Literal["en", "id"] = "en"


class AppHeaders(BaseModel):
    user_agent: str | None = None


@router.get("/", status_code=status.HTTP_200_OK, tags=["Root"])
async def root(
    app_cookie: Annotated[AppCookies, Cookie()],
    app_header: Annotated[AppHeaders, Header()],
    session: sessionDep,
):
    db_result = (await session.exec(select(5))).one()

    greetings = {"en": "Welcome to", "id": "Selamat Datang ke"}
    greeting = greetings.get(app_cookie.lang or "en")
    return {
        "message": f"{greeting} rent a room",
        "user-agent": app_header.user_agent,
        "db_result": db_result,
    }


@router.get("/preferences", status_code=status.HTTP_200_OK)
def set_preferences(response: Response):
    app_cookie = AppCookies()

    response.set_cookie(key="theme", value=app_cookie.theme)
    response.set_cookie(key="lang", value=app_cookie.lang)
    return {"message": "Preferences updated"}
