from core.exceptions import exception_handler
from files.dto import PreparedUploadFileDTO, ResourceDTO, DownloadDTO
from files.exceptions import (
    IncorrectPathError,
    NotExistedResourceError,
    NullContentError,
    ResourceAlreadyExists,
    IncorrectResourceTypeError,
    IncorrectSearchQueryError,
)
from files.services.directory import DirectoryService
from files.storage.s3 import S3Storage
from files.storage.paths import StoragePathBuilder


class ResourceService:
    def __init__(
        self,
        storage_location_builder: StoragePathBuilder,
        directory_service: DirectoryService,
        storage: S3Storage,
    ):
        self.storage_location_builder = storage_location_builder
        self.directory_service = directory_service
        self.storage = storage

    def get_resource(self, user_id, path):
        storage_location = self.storage_location_builder.build_user_storage_location(
            user_id=user_id, path=path
        )
        if not storage_location.resource_name:
            raise IncorrectPathError
        directory_contents = self.directory_service.get_directory_contents(
            user_id=user_id, path=storage_location.parent_path
        )
        for item in directory_contents:
            if (
                item.name == storage_location.resource_name
                and item.type == storage_location.resource_type
            ):
                return item
        raise NotExistedResourceError

    def upload_resources(self, user_id, target_path, content):
        if not content:
            raise NullContentError
        self.directory_service.ensure_directory_exists(
            user_id=user_id, path=target_path
        )
        prepared_uploaded_files = []
        prepared_key = set()
        uploaded_files_result = []
        for uploaded_file in content:
            relative_path = target_path + uploaded_file.name

            file_location = self.storage_location_builder.build_user_storage_location(
                user_id=user_id, path=relative_path
            )

            if file_location.resource_type != "FILE":
                raise IncorrectPathError
            if file_location.storage_key in prepared_key or self.storage.object_exists(
                file_location.storage_key
            ):
                raise ResourceAlreadyExists
            prepared_key.add(file_location.storage_key)
            prepared_resource_dto = PreparedUploadFileDTO(
                file_object=uploaded_file,
                file_location=file_location,
                content_type=uploaded_file.content_type,
                size=uploaded_file.size,
            )
            prepared_uploaded_files.append(prepared_resource_dto)
        for uploaded_file in prepared_uploaded_files:
            uploaded_file.file_object.seek(0)
            self.storage.upload_fileobj(
                key=uploaded_file.file_location.storage_key,
                content=uploaded_file.file_object,
            )
            resource_dto = ResourceDTO(
                path=uploaded_file.file_location.parent_path,
                name=uploaded_file.file_location.resource_name,
                type=uploaded_file.file_location.resource_type,
                size=uploaded_file.size,
            )
            uploaded_files_result.append(resource_dto)
        return uploaded_files_result

    def delete_resource(self, user_id, target_path):
        resource = self.get_resource(user_id=user_id, path=target_path)
        if resource.type == "DIRECTORY":
            self.directory_service.delete_folder(user_id=user_id, path=target_path)
            return resource
        else:
            storage_location = (
                self.storage_location_builder.build_user_storage_location(
                    user_id=user_id, path=target_path
                )
            )
            self.storage.delete_object(key=storage_location.storage_key)
            return resource

    def move_file(self, user_id, path, target_path):
        source_file = self.get_resource(user_id=user_id, path=path)
        if source_file.type != "FILE":
            raise IncorrectResourceTypeError
        source_file_storage_location = (
            self.storage_location_builder.build_user_storage_location(
                user_id=user_id, path=path
            )
        )

        possible_file_storage_location = (
            self.storage_location_builder.build_user_storage_location(
                user_id=user_id, path=target_path
            )
        )
        if possible_file_storage_location.resource_type != "FILE":
            raise IncorrectResourceTypeError

        self.directory_service.ensure_directory_exists(
            user_id=user_id,
            path=possible_file_storage_location.parent_path,
        )

        if not self.storage.object_exists(
            key=possible_file_storage_location.storage_key
        ):
            self.storage.move_object(
                key=source_file_storage_location.storage_key,
                new_key=possible_file_storage_location.storage_key,
            )
            return self.get_resource(user_id=user_id, path=target_path)
        raise ResourceAlreadyExists

    def move_resource(self, user_id, path, target_path):
        source_file = self.get_resource(user_id=user_id, path=path)
        if source_file.type == "FILE":
            return self.move_file(user_id=user_id, path=path, target_path=target_path)
        else:
            return self.directory_service.move_folder(
                user_id=user_id, path=path, target_path=target_path
            )

    def _map_storage_object_to_resource_dto(self, storage_object, prefix):
        relative_key = storage_object["Key"].removeprefix(prefix)
        if not relative_key:
            return None
        if relative_key.endswith("/"):
            directory_key = relative_key.rstrip("/")
            parent, _, name = directory_key.rpartition("/")
            path = f"{parent}/" if parent else ""
            return ResourceDTO(type="DIRECTORY", path=path, size=None, name=name)
        else:
            parent, _, name = relative_key.rpartition("/")
            path = f"{parent}/" if parent else ""
            return ResourceDTO(
                type="FILE", path=path, size=storage_object["Size"], name=name
            )

    def search_resources(self, user_id, query):
        if not isinstance(query, str) or not query.strip():
            raise IncorrectSearchQueryError
        prefix = self.storage_location_builder.get_prefix_by_user_id(user_id)
        objects = self.storage.get_all_objects_by_prefix(prefix)
        search_results = []
        normalized_query = query.strip().lower()
        for obj in objects:
            resource = self._map_storage_object_to_resource_dto(obj, prefix)
            if resource is not None:
                if normalized_query in resource.name.lower():
                    search_results.append(resource)
        return search_results

    def download_file(self, user_id, path):
        storage_location = self.storage_location_builder.build_user_storage_location(
            user_id=user_id, path=path
        )
        obj = self.storage.get_object(key=storage_location.storage_key)
        return DownloadDTO(
            file_object=obj["Body"],
            filename=storage_location.resource_name,
            size=obj.get("ContentLength"),
        )

    def download_resource(self, user_id, target_path):
        pass
