import rest_framework.views

from rest_framework.exceptions import ValidationError
from rest_framework import response
from rest_framework.response import Response


def exception_handler_for_api(exc, context):
    default_response = rest_framework.views.exception_handler(exc, context)
    if default_response is None:
        return None
    if isinstance(exc, ValidationError):
        default_response.data = {"message": "Ошибка валидации"}
        return default_response
    return default_response


