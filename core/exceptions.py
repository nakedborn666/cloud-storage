from rest_framework import status
from rest_framework.response import Response
from files.exceptions import (
    FolderAlreadyExistsError,
    IncorrectPathError,
    IncorrectResourceTypeError,
    IncorrectUserIdError,
    NotExistedDirectoryError,
    NotExistedResourceError,
    NullContentError,
    ResourceAlreadyExists,
    TooBigStoragePath,
    IncorrectSearchQueryError,
)
import rest_framework.views
from rest_framework.exceptions import ValidationError


ERROR_RESPONSES = {
    IncorrectUserIdError: (
        status.HTTP_500_INTERNAL_SERVER_ERROR,
        "Некорректные данные пользователя",
    ),
    IncorrectPathError: (
        status.HTTP_400_BAD_REQUEST,
        "Неверный путь",
    ),
    TooBigStoragePath: (
        status.HTTP_400_BAD_REQUEST,
        "Слишком длинный путь хранилища",
    ),
    IncorrectResourceTypeError: (
        status.HTTP_400_BAD_REQUEST,
        "Неверный тип ресурса",
    ),
    NullContentError: (
        status.HTTP_400_BAD_REQUEST,
        "Файлы не переданы",
    ),
    NotExistedDirectoryError: (
        status.HTTP_404_NOT_FOUND,
        "Директория не найдена",
    ),
    FolderAlreadyExistsError: (
        status.HTTP_409_CONFLICT,
        "Папка уже существует",
    ),
    NotExistedResourceError: (
        status.HTTP_404_NOT_FOUND,
        "Ресурс не найден",
    ),
    ResourceAlreadyExists: (
        status.HTTP_409_CONFLICT,
        "Ресурс уже существует",
    ),
    IncorrectSearchQueryError: (
        status.HTTP_400_BAD_REQUEST,
        "Невалидный или отсутствующий поисковый запрос",
    ),
}


def exception_handler(exc, context):
    error = ERROR_RESPONSES.get(type(exc))
    if error is not None:
        status_code, message = error
        return Response(status=status_code, data={"message": message})

    default_response = rest_framework.views.exception_handler(exc, context)

    if default_response is None:
        return None

    if isinstance(exc, ValidationError):
        default_response.data = {"message": "Ошибка валидации"}

    return default_response
