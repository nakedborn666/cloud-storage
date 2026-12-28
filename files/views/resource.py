from rest_framework.response import Response
from rest_framework.viewsets import ViewSet
from files.serializer import ResourceSerializer
from files.services.directory import DirectoryService
from files.services.resource import ResourceService
from files.storage.s3 import S3Storage
from files.storage.paths import StoragePathBuilder


class ResourceViewSet(ViewSet):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.storage_path_builder = StoragePathBuilder()
        self.storage = S3Storage()
        self.directory_service = DirectoryService(
            storage_path_builder=self.storage_path_builder,
            storage=self.storage,
        )
        self.resource_service = ResourceService(
            path_service=self.storage_path_builder,
            directory_service=self.directory_service,
            storage=self.storage,
        )

    def get_resource(self, request):
        if not request.user.is_authenticated:
            return Response(status=401, data={"message": "пользователь не авторизован"})

        resource = self.resource_service.get_resource(
            request.user.id, request.query_params.get("path")
        )
        serializer = ResourceSerializer(resource)
        return Response(status=200, data=serializer.data)

    def upload_resource(self, request):
        if not request.user.is_authenticated:
            return Response(status=401, data={"message": "пользователь не авторизован"})
        content = request.FILES.getlist("object")
        resources = self.resource_service.upload_resources(
            user_id=request.user.id,
            target_path=request.query_params.get("path"),
            content=content,
        )
        serializer = ResourceSerializer(resources, many=True)
        return Response(status=201, data=serializer.data)

    def delete_resource(self, request):
        if not request.user.is_authenticated:
            return Response(status=401, data={"message": "пользователь не авторизован"})

        self.resource_service.delete_resource(
            user_id=request.user.id, target_path=request.query_params.get("path")
        )
        return Response(status=204)
