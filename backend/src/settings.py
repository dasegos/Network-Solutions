# Side imports
import os
from dotenv import load_dotenv
from dataclasses import dataclass


load_dotenv()


@dataclass 
class Settings:
    ADMIN_LOGIN    : str = os.getenv('ADMIN_LOGIN')
    ADMIN_PASSWORD : str = os.getenv('ADMIN_PASSWORD')
    DB_NAME        : str = 'requests.db'
    DATABASE_URL   : str = f'sqlite+aiosqlite:///{DB_NAME}'
    ALGORITHM      : str = os.getenv('ALGORITHM')
    SECRET_KEY     : str = os.getenv('SECRET_KEY')


GLOBAL_SETTINGS = Settings()