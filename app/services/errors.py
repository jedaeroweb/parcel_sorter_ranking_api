class ServiceError(Exception):
    status_code = 400

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class UnknownGameError(ServiceError):
    status_code = 404


class InvalidTokenError(ServiceError):
    status_code = 401


class SessionAlreadyUsedError(ServiceError):
    status_code = 409


class ScoreValidationError(ServiceError):
    status_code = 422
