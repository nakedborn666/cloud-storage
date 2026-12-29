from rest_framework.response import Response
from rest_framework.viewsets import ViewSet
from files.serializer import ResourceSerializer
from files.services.directory import DirectoryService
from files.services.resource import ResourceService
from files.storage.s3 import S3Storage
from files.storage.paths import StoragePathBuilder
from django.http import StreamingHttpResponse
from django.utils.http import content_disposition_header
from files.views.files_streaming import stream_file


class ResourceViewSet(ViewSet):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.storage_location_builder = StoragePathBuilder()
        self.storage = S3Storage()
        self.directory_service = DirectoryService(
            storage_location_builder=self.storage_location_builder,
            storage=self.storage,
        )
        self.resource_service = ResourceService(
            storage_location_builder=self.storage_location_builder,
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

    def move_resource(self, request):
        if not request.user.is_authenticated:
            return Response(status=401, data={"message": "пользователь не авторизован"})
        moved_resource = self.resource_service.move_resource(
            user_id=request.user.id,
            path=request.query_params.get("from"),
            target_path=request.query_params.get("to"),
        )
        serializer = ResourceSerializer(moved_resource)
        return Response(status=200, data=serializer.data)

    def search_resource(self, request):
        if not request.user.is_authenticated:
            return Response(status=401, data={"message": "пользователь не авторизован"})
        resources = self.resource_service.search_resources(
            user_id=request.user.id, query=request.query_params.get("query")
        )
        serializer = ResourceSerializer(resources, many=True)
        return Response(status=200, data=serializer.data)

    def download_resource(self, request):
        if not request.user.is_authenticated:
            return Response(status=401, data={"message": "пользователь не авторизован"})

        download = self.resource_service.download_resource(
            user_id=request.user.id,
            path=request.query_params.get("path"),
        )

        response = StreamingHttpResponse(
            stream_file(download.file_object),
            content_type=download.content_type,
        )
        response["Content-Disposition"] = content_disposition_header(
            True,
            download.filename,
        )

        if download.size is not None:
            response["Content-Length"] = str(download.size)

        return response
