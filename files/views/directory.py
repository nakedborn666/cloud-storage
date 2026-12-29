from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from files.exceptions import (
    FolderAlreadyExistsError,
    IncorrectPathError,
    IncorrectUserIdError,
    NotExistedDirectoryError,
    TooBigStoragePath,
)
from files.serializer import ResourceSerializer
from files.services.directory import DirectoryService
from files.storage.s3 import S3Storage
from files.storage.paths import StoragePathBuilder


class DirectoryViewSet(ViewSet):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.storage_location_builder = StoragePathBuilder()
        self.storage = S3Storage()
        self.directory_service = DirectoryService(
            storage_location_builder=self.storage_location_builder,
            storage=self.storage,
        )

    def list_directory(self, request):
        if not request.user.is_authenticated:
            return Response(status=401, data={"message": "пользователь не авторизован"})

        if "path" in request.query_params:
            try:
                contents = self.directory_service.get_directory_contents(
                    path=request.query_params["path"], user_id=request.user.id
                )
                serializer = ResourceSerializer(contents, many=True)
                return Response(status=200, data=serializer.data)
            except IncorrectPathError:
                return Response(
                    status=400, data={"message": "Неверный путь директории"}
                )
            except TooBigStoragePath:
                return Response(
                    status=400, data={"message": "Слишком длинный путь хранилища"}
                )
            except IncorrectUserIdError:
                return Response(status=500, data={"message": "Неверные данные"})
            except NotExistedDirectoryError:
                return Response(
                    status=404, data={"message": "Несуществующая директория"}
                )
        else:
            return Response(status=400, data={"message": "Отсутствует путь директории"})

    def create_directory(self, request):
        if not request.user.is_authenticated:
            return Response(status=401, data={"message": "пользователь не авторизован"})

        if "path" not in request.query_params:
            return Response(status=400, data={"message": "Параметр path обязателен"})

        try:
            result = self.directory_service.create_folder(
                path=request.query_params["path"], user_id=request.user.id
            )
            serializer = ResourceSerializer(result)
            return Response(status=201, data=serializer.data)
        except IncorrectPathError:
            return Response(status=400, data={"message": "Неверный путь директории"})
        except NotExistedDirectoryError:
            return Response(status=404, data={"message": "Несуществующая директория"})
        except FolderAlreadyExistsError:
            return Response(status=409, data={"message": "Папка уже существует"})
        except TooBigStoragePath:
            return Response(
                status=400, data={"message": "Слишком длинный путь хранилища"}
            )
        except IncorrectUserIdError:
            return Response(status=500, data={"message": "Неверные данные"})
