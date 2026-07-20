# Side imports
from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, Field, model_validator

# Project imports
from src.database.models import Status, Priority


class RequestInstance(BaseModel):
    id          : int
    title       : str
    description : Optional[str]
    status      : Status
    priority    : Priority
    created_at  : datetime
    updated_at  : datetime

    model_config = ConfigDict(from_attributes=True)


class RequestInstancesList(BaseModel):
    amount   : int                   = None
    requests : list[RequestInstance] = list()

    @model_validator(mode='after')
    def validate_amount_field(self):
        self.amount = len(self.requests)
        return self


class CreateRequest(BaseModel):
    title       : str           = Field(min_length=3, max_length=120)
    description : Optional[str] = Field(max_length=1000, default=None)
    status      : Status        = Field(default=Status.NEW)
    priority    : Priority      = Field(default=Priority.NORMAL)


class UpdateRequest(BaseModel):
    title       : Optional[str]      = Field(min_length=3,  max_length=120, default=None)
    description : Optional[str]      = Field(max_length=1000, default=None)
    status      : Optional[Status]   = None
    priority    : Optional[Priority] = None
    

class FilterEnumParams(BaseModel):
    status   : Optional[Status]   = None
    priority : Optional[Priority] = None


class FilterTextParams(BaseModel):
    full_match  : bool          = True
    title       : Optional[str] = None
    description : Optional[str] = None


class SortingParams(BaseModel):
    page       : int                    = Field(gt=0, default=1)
    per_page   : int                    = Field(gt=0, default=10)
    sort_by    : str                    = 'created_at'
    sort_order : Literal['asc', 'desc'] = 'asc'