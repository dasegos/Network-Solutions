# Side imports
from fastapi import Depends
from typing import Annotated
from sqlalchemy import event
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

# Project imports
from src.database.models import Base
from src.settings import GLOBAL_SETTINGS


engine = create_async_engine(url=GLOBAL_SETTINGS.DATABASE_URL, echo=True)
session_maker = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

async def get_session():
    async with session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception as e:
            await session.rollback()
            raise e

SessionDep = Annotated[AsyncSession, Depends(get_session)]

# Overriding SQLAlchemy function to implement valid 'ilike-statements' with Cyrillic
@event.listens_for(engine.sync_engine, 'connect')
def receive_connect(dbapi_connection, connection_record):
    dbapi_connection.create_function(
        'lower', 1, lambda s: s.lower() if s else s
    )                                                       

# For debugging purposes
# Automatic database creation 
async def create_database():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        
# Automatic database deletion 
async def drop_database():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

