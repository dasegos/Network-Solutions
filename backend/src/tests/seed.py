# Side imports
import asyncio

# Project imports
from src.database.engine import session_maker
from src.database.crud import RequestsService
from src.utils import parse_excel


async def main():
    async with session_maker() as session:
        service = RequestsService(session)
        data = await parse_excel('Data.xlsx')
        await service.add_many(data)
        await session.commit()

if __name__ == '__main__':
    asyncio.run(main())