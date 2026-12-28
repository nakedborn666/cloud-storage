from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from files.exceptions import (
    IncorrectPathError,
    IncorrectUserIdError,
    NotExistedDirectoryError,
    TooBigStoragePath,
    NotExistedResourceError,
)
from files.serializer import ResourceSerializer
from files.service import StorageService


class ResourceViewSet(ViewSet):
    def get_resource(self, request):
        if not request.user.is_authenticated:
            return Response(status=401, data={"message": "пользователь не авторизован"})

        service = StorageService()
        try:
            resource = service.get_resource(
                request.user.id, request.query_params["path"]
            )
            serializer = ResourceSerializer(resource)
            return Response(status=200, data=serializer.data)
        except NotExistedResourceError:
            return Response(status=404, data={"message": "Ресурс не найден"})
        except NotExistedDirectoryError:
            return Response(
                status=404, data={"message": "директория ресурса не найдена"}
            )
        except IncorrectPathError:
            return Response(status=400, data={"message": "Ресурс не найден"})
        except TooBigStoragePath:
            return Response(status=400, data={"message": "Ресурс не найден"})

        except IncorrectUserIdError:
            return Response(status=500, data={"message": "Некорректные данные"})
