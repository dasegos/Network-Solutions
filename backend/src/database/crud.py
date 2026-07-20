# Side imports
from sqlalchemy import select, update, desc, func
from sqlalchemy.exc import SQLAlchemyError
from typing import Optional, Generic, TypeVar, Any

# Project imports
from src.database.engine import SessionDep
from src.database.models import Request, Base, Status
from src.exceptions import RequestAlreadyCompletedError, InstanceNotFoundError, InvalidDataTransmitted


T = TypeVar('T', bound=Base)


class BaseService(Generic[T]):
    model: type[T] = None

    def __init__(self, session: SessionDep) -> None:
        self.session = session

    # CREATE
    async def add_one(self, **values) -> None:
        """
        A universal method for adding a single instance to a table.

        Parameters
        ----------
        **values: `dict[str, Any]`, not required (new instance values)
        
        Return
        ------
        `None`

        Raises
        ------
        `SQLAlchemyError`
        """
        new_instance = self.model(**values)
        try:
            self.session.add(new_instance)
            await self.session.flush()
        except SQLAlchemyError as e:
            await self.session.rollback()
            raise e
        return new_instance
    
    # CREATE
    async def add_many(self, instances: list[dict[str, Any]]) -> None:
        """
        A universal method for adding multiple instances to a table.

        Parameters
        ----------
        instances: `list[dict[str, Any]`, required (list of dictionaries containing instances data)

        Return
        ------
        `None`

        Raises
        ------
        `SQLAlchemyError`
        """
        new_instances = [self.model(**values) for values in instances]
        try:
            self.session.add_all(new_instances)
            await self.session.flush()
        except SQLAlchemyError as e:
            await self.session.rollback()
            raise e
        return new_instances
    
    # READ
    async def get_one_by_pk(self, instance_id: int) -> Optional[T]:
        """
        A universal method for retrieving a single record from a table by primary key.

        Parameters
        ----------
        instance_id: `int`, required (primary key)

        Return
        ------
        `Optional[T]` (record from a database or `None`)
        """

        query = select(self.model).where(self.model.id == instance_id)
        result = await self.session.execute(query)
        request = result.scalars().first()
        return request
    
    # READ
    async def get_many(self, 
        page: int = 1, 
        per_page: int = 10, 
        sort_by: str = 'created_at',
        sort_order: str = 'asc',
        filter_text_query: dict[str, Any] = dict(),
        **filters) -> dict[str, list[T] | Any]:
        """
        A universal method for retrieving multiple records from a table. Supports sorting and clauses.

        Parameters
        ----------
        page: `int`, not required (page number) (default = `1`)
        per_page: `int`, not required (amount of instances per page) (default = `10`)
        sort_by: `str`, not required (field to sort by) (default = `"created_at"`)
        sort_order: `str`, not required (sorting order: ascending or descending) (default = `"asc"`)
        filter_text_query: `dict[str, Any]`, not required (filters to text and description fields) (default = `{}`)
        **filters: `dict[str, Any]`, not required (strict filters)

        Return
        ------
        `dict[str, list[T] | Any]` (a dictionary containing a list of all records from a database or an empty list and amount of retrieved records)
        """

        # Checking if we can sort by a passed field
        if not hasattr(self.model, sort_by): 
            raise InvalidDataTransmitted(f'Can not sort by a non-existent field ({sort_by})!')
        
        # Checking if sort order is descendant
        if sort_order not in ['asc', 'desc']:
            raise InvalidDataTransmitted(f'Unknown sorting order ({sort_order})!')
        
        if sort_order == 'desc':
            sort_by = desc(sort_by) # sorts in ascending order by default
        
        # Checking if title has to match fully -> if it does, then we can filter it through `filter_by` with other filters
        if filter_text_query.get('full_match') and filter_text_query.get('title'):
            filters['title'] = filter_text_query.get('title')

        query = select(self.model).filter_by(**filters).order_by(sort_by).limit(per_page).offset((page - 1)*per_page)

        if filter_text_query.get('description'):
            query = query.where(func.lower(self.model.description).ilike(f'%{filter_text_query.get('description').lower()}%')) # filtering description with full match is illogical

        if not filter_text_query.get('full_match') and filter_text_query.get('title'):
            query = query.where(func.lower(self.model.title).ilike(f'%{filter_text_query.get('title').lower()}%')) # filtering title if it doesn't have to match fully

        result = await self.session.execute(query)
        requests = result.scalars().all()
        return {'requests': requests}
    
    # UPDATE
    async def update_instance_by_pk(self, instance_id: int, values: dict[str, Any]) -> None:
        """
        A universal method for updating a single record from a table by primary key.
        
        Parameters
        ----------
        instance_id: `int`, required (primary key)
        values: `dict[str, Any]`, required (fields to update)

        Return
        ------
        `None`

        Raises
        ------
        `InstanceNotFoundError`
        `SQLAlchemyError`
        """
        try:
            instance = await self.session.get(self.model, instance_id) 
            if not instance:
                raise InstanceNotFoundError
            for key, value in values.items():
                if hasattr(instance, key):
                    setattr(instance, key, value)
            await self.session.flush()
        except SQLAlchemyError as e:
            await self.session.rollback()
            raise e
        
    # UPDATE
    async def update_many(self, values: dict[str, Any], filters: dict[str, Any] = dict()) -> int:
        """
        A universal method for updating multiple records from a table. Supports clauses.

        Parameters
        ----------
        values: `dict[str, Any]`, required (new values for instances)
        filters: `dict[str, Any]`, not required (filters to retrieve only particular instances) (default = `{}`)

        Return
        ------
        `int` (amount of rows updated)

        Raises
        ------
        `SQLAlchemyError`
        """
        try:
            query = update(self.model).filter_by(**filters).values(**values)
            result = await self.session.execute(query)
            await self.session.flush()
            return result.rowcount
        except SQLAlchemyError as e:
            await self.session.rollback()
            raise e
        
    # DELETE
    async def delete_instance_by_pk(self, instance_id: int) -> None:
        """
        A universal method for deleting a single record from a table by primary key.

        Parameters
        ----------
        instance_id: `int`, required (primary key)

        Return
        ------
        `None`

        Raises
        ------
        `InstanceNotFoundError`
        """
        instance = await self.session.get(self.model, instance_id) 
        if not instance:
            raise InstanceNotFoundError
        await self.session.delete(instance)
        await self.session.flush()
    

class RequestsService(BaseService[Request]):
    model = Request

    # UPDATE
    async def set_new_status(self, request_id: int, new_status: int) -> None:
        """
        A method for changing status of a request.

        Parameters
        ----------
        request_id: `int`, required (primary key)
        new_status: `int`, required (any of the possible statuses)

        Return
        ------
        `None`

        Raises
        ------
        `InstanceNotFoundError`
        `RequestAlreadyCompletedError`
        """
        request = await self.session.get(self.model, request_id)
        if not request:
            raise InstanceNotFoundError
        if request:
            if request.status == Status.DONE:
                raise RequestAlreadyCompletedError
            request.status = new_status
            await self.session.flush()

    # UPDATE
    async def update_instance_by_pk(self, instance_id: int, values: dict[str, Any]) -> None:
        """
        A method for updating a single request from a table by primary key.

        Parameters
        ----------
        request_id: `int`, required (primary key)
        values: `dict[str, Any]`, required (fields to update)

        Return
        ------
        `None`

        Raises
        ------
        `InstanceNotFoundError`
        `RequestAlreadyCompletedError`
        `SQLAlchemyError`
        """
        try:
            instance = await self.session.get(self.model, instance_id) 
            if not instance:
                raise InstanceNotFoundError
            if instance:
                if instance.status == Status.DONE:
                    raise RequestAlreadyCompletedError
                for key, value in values.items():
                    if hasattr(instance, key):
                        setattr(instance, key, value)
                await self.session.flush()
        except SQLAlchemyError as e:
            await self.session.rollback()
            raise e

    # DELETE
    async def delete_instance_by_pk(self, request_id: int) -> None:
        """
        A method for deleting a single request from a table by primary key.

        Parameters
        ----------
        request_id: `int`, required (primary key)

        Return
        ------
        `None`

        Raises
        ------
        `InstanceNotFoundError`
        `RequestAlreadyCompletedError`
        """
        request = await self.session.get(self.model, request_id) 
        if not request:
            raise InstanceNotFoundError
        if request:
            if request.status == Status.DONE:
                raise RequestAlreadyCompletedError
            await self.session.delete(request)
            await self.session.flush()
