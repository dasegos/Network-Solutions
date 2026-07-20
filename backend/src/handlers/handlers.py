# Side imports
from fastapi import APIRouter, Request, Depends, Body, status
from fastapi.responses import JSONResponse
from typing import Annotated

# Project imports
from src.database.crud import RequestsService
from src.exceptions import RequestAlreadyCompletedError, InstanceNotFoundError, InvalidDataTransmitted
from src.schemas.schemas import CreateRequest, UpdateRequest, FilterEnumParams, FilterTextParams, SortingParams, RequestInstance, RequestInstancesList


router = APIRouter(prefix='/api')



@router.get(
    '/requests/{request_id}',
    response_model=RequestInstance,
    summary='Получение одной заявки по ID',
    description='Получает одну заявку по ID. Если такой заявки нет, возвращает `HTTP_NOT_FOUND_404`',
    tags=['READ', 'SINGLE'],
)
async def get_request(
    request_id: int,
    service: Annotated[RequestsService, Depends()]
):
    result = await service.get_one_by_pk(request_id)
    if not result:
        raise InstanceNotFoundError
    return result


@router.get(
    '/requests', 
    response_model=RequestInstancesList,
    summary='Получение нескольких заявок',
    description='Получает несколько заявок. Поддерживает сортировку и фильтры.',
    tags=['READ', 'MULTIPLE'],
)
async def get_all_requests(
    service: Annotated[RequestsService, Depends()],
    filter_enum_query: FilterEnumParams = Depends(),
    filter_text_query: FilterTextParams = Depends(),
    sorting_query: SortingParams = Depends()
):
    filter_enum_query = filter_enum_query.model_dump(exclude_none=True)
    filter_text_query = filter_text_query.model_dump()
    sorting_query = sorting_query.model_dump()

    result = await service.get_many(sorting_query.get('page'), 
                                    sorting_query.get('per_page'), 
                                    sorting_query.get('sort_by'), 
                                    sorting_query.get('sort_order'),
                                    filter_text_query,
                                    **filter_enum_query)
    return result


@router.post(
    '/requests',
    summary='Создание заявки',
    description='Создает новую заявку по переданным данным.',
    tags=['CREATE', 'SINGLE'],
)
async def create_request(
    request: CreateRequest,
    service: Annotated[RequestsService, Depends()]
):
    request = request.model_dump()
    await service.add_one(**request)
    return request

@router.patch(
    '/requests/{request_id}',
    summary='Обновление заявки',
    description='Изменяет заявку с переданным ID, меняя только переданные поля. Если заявка завершена (т.е. имеет статус done), то возвращает ошибку о том, что завершенную заявки нельзя удалять или модифицировать.',
    tags=['UPDATE', 'SINGLE'],
)
async def update_request(
    request_id: int,
    request: UpdateRequest,
    service: Annotated[RequestsService, Depends()]
):
    request = request.model_dump(exclude_none=True)
    await service.update_instance_by_pk(request_id, request)
    return {'message': 'success'}

@router.delete(
    '/requests/{request_id}',
    summary='Удаление одной заявки по ID',
    description='Удаляет заявку с переданным ID. Если заявка завершена (т.е. имеет статус done), то возвращает ошибку о том, что завершенную заявки нельзя удалять или модифицировать.',
    tags=['DELETE', 'SINGLE']
)
async def delete_request(
    request_id: int,
    service: Annotated[RequestsService, Depends()]
):
    await service.delete_instance_by_pk(request_id)
    return {'message': 'success'}


@router.patch(
    '/requests/set_status/{request_id}',
    summary='Изменение статуса заявки по ID',
    description='Изменяет статус заявки с переданным ID на новый переданный статус. Если заявка завершена (т.е. имеет статус done), то возвращает ошибку о том, что завершенную заявки нельзя удалять или модифицировать.',
    tags=['UPDATE', 'SINGLE']
)
async def change_status(
    request_id: int, 
    status: Annotated[int, Body()],
    service: Annotated[RequestsService, Depends()]
):
    await service.set_new_status(request_id, status)
    return {'message': 'success'}






def request_already_completed_error(request: Request, exc: RequestAlreadyCompletedError):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={'message' : 'You can not edit or delete an instance of a completed request!'}
    )

def instance_not_found_error(request: Request, exc: InstanceNotFoundError):
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={'message' : 'Instance not found!'}
    )

def invalid_data_transmitted(request: Request, exc: InvalidDataTransmitted):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={'message' : f'Invalid data was transmitted. {exc.data_msg}'}
    )