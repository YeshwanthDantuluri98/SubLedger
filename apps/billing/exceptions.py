from rest_framework.response import Response
from rest_framework.views import (
    exception_handler,
)


class DomainError(Exception):
    status_code = 400

    def __init__(self, detail):
        self.detail = detail
        super().__init__(detail)


class NotFoundError(DomainError):
    status_code = 404


class ConflictError(DomainError):
    status_code = 409


class BusinessRuleError(DomainError):
    status_code = 422


def custom_exception_handler(
    exc,
    context,
):
    if isinstance(exc, DomainError):
        return Response(
            {
                "detail": exc.detail,
            },
            status=exc.status_code,
        )

    return exception_handler(
        exc,
        context,
    )