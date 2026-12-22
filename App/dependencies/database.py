from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import create_async_engine
from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession

sqlite_filename = "database.db"
sqlite_url = f"sqlite+aiosqlite:///{sqlite_filename}"

engine = create_async_engine(sqlite_url, echo=True)


async def create_db_and_tables():
    import App.models.booking
    import App.models.user
    import App.models.room  # noqa: F401

    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)


async def get_session():
    async with AsyncSession(engine) as session:
        yield session


sessionDep = Annotated[AsyncSession, Depends(get_session)]
