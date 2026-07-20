# Side imports
from fastapi import FastAPI
import uvicorn

# Project imports
from src.utils import TAGS_METADATA
from src.dependencies import lifespan
from src.handlers.handlers import router, request_already_completed_error, instance_not_found_error, invalid_data_transmitted
from src.exceptions import RequestAlreadyCompletedError, InstanceNotFoundError, InvalidDataTransmitted


app = FastAPI(lifespan=lifespan, openapi_tags=TAGS_METADATA)

app.include_router(router)
app.add_exception_handler(RequestAlreadyCompletedError, request_already_completed_error)
app.add_exception_handler(InstanceNotFoundError, instance_not_found_error)
app.add_exception_handler(InvalidDataTransmitted, invalid_data_transmitted)


if __name__ == '__main__':
    uvicorn.run(app, host='0.0.0.0', port=7654, log_level='error')