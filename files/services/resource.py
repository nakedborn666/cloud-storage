from core.exceptions import exception_handler
from files.dto import PreparedUploadFileDTO, ResourceDTO
from files.exceptions import (
    IncorrectPathError,
    NotExistedResourceError,
    NullContentError,
    ResourceAlreadyExists,
)
from files.services.directory import DirectoryService
from files.storage.s3 import S3Storage
from files.storage.paths import StoragePathBuilder


class ResourceService:
    def __init__(
        self,
        path_service: StoragePathBuilder,
        directory_service: DirectoryService,
        storage: S3Storage,
    ):
        self.path_service = path_service
        self.directory_service = directory_service
        self.storage = storage

    def get_resource(self, user_id, path):
        storage_location = self.path_service.build_user_storage_location(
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

            file_location = self.path_service.build_user_storage_location(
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
            storage_location = self.path_service.build_user_storage_location(
                user_id=user_id, path=target_path
            )
            self.storage.delete_object(key=storage_location.storage_key)
            return resource
