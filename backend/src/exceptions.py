class ServiceException(Exception):
    pass


class RequestAlreadyCompletedError(ServiceException):
    def __str__(self) -> str:
        return 'Can not edit or delete the entity of a completed request.'
    

class InstanceNotFoundError(ServiceException):
    def __str__(self) -> str:
        return 'Can not delete or modify a non-existent instance.'
    

class InvalidDataTransmitted(ServiceException):
    def __init__(self, data_msg: str) -> None:
        self.data_msg = data_msg

    def __str__(self) -> str:
        return f'Invalid data transmitted.\n{self.data_msg}'