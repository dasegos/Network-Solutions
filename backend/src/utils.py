import pandas
from typing import Any


TAGS_METADATA = [
    {'name': 'CREATE', 'description': 'Операции создания'},
    {'name': 'READ', 'description': 'Операции чтения'},
    {'name': 'UPDATE', 'description': 'Операции обновления'},
    {'name': 'DELETE', 'description': 'Операции удаления'},
    {'name': 'SINGLE', 'description': 'Один объект'},
    {'name': 'MULTIPLE', 'description': 'Несколько объектов'},
]


async def parse_excel(filepath: str, sheet_name: str = 'Лист1') -> dict[str, Any]:
    dataframe = pandas.read_excel(filepath, sheet_name=sheet_name)
    dict_list = dataframe.to_dict(orient='records')
    return dict_list