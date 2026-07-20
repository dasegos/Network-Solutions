# Side imports
from fastapi import FastAPI
from contextlib import asynccontextmanager

# Project imports
from src.database.engine import create_database # drop_database


@asynccontextmanager
async def lifespan(app: FastAPI):

    await create_database()

    yield
    # await drop_database() # For debugging purposes