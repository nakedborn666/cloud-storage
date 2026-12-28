from files.dto import ResourceDTO
from files.exceptions import (
    FolderAlreadyExistsError,
    IncorrectPathError,
    NotExistedDirectoryError,
    IncorrectResourceTypeError,
)
from files.storage.s3 import S3Storage
from files.storage.paths import StoragePathBuilder


class DirectoryService:
    def __init__(self, storage_path_builder: StoragePathBuilder, storage: S3Storage):
        self.storage_path_builder = storage_path_builder
        self.storage = storage

    def ensure_directory_exists(self, user_id, path):
        directory_location_dto = self.storage_path_builder.build_user_storage_location(
            user_id=user_id, path=path
        )
        if directory_location_dto.resource_type != "DIRECTORY":
            raise IncorrectResourceTypeError
        self.get_directory_contents(user_id=user_id, path=path)
        return directory_location_dto

    def get_directory_contents(self, user_id, path):
        storage_location = self.storage_path_builder.build_user_storage_location(
            user_id=user_id, path=path
        )

        if path != "" and not path.endswith("/"):
            raise IncorrectPathError

        result = self.storage.get_objects_from_bucket_by_prefix(
            prefix=storage_location.storage_key, delimiter="/"
        )
        contents = []
        folders = []

        for item in result.get("Contents", []):
            key = item["Key"]

            if key == storage_location.storage_key:
                continue

            size = item["Size"]
            contents.append(
                ResourceDTO(
                    path=path,
                    name=key.removeprefix(storage_location.storage_key).rstrip("/"),
                    type="FILE",
                    size=size,
                )
            )

        for item in result.get("CommonPrefixes", []):
            folder_prefix = item["Prefix"]
            folders.append(
                ResourceDTO(
                    path=path,
                    name=folder_prefix.removeprefix(
                        storage_location.storage_key
                    ).rstrip("/"),
                    type="DIRECTORY",
                    size=None,
                )
            )

        if contents or folders:
            return contents + folders

        elif path == "" or self.storage.object_exists(storage_location.storage_key):
            return []

        raise NotExistedDirectoryError

    def create_folder(self, user_id, path):
        storage_location = self.ensure_directory_exists(user_id=user_id, path=path)

        if not storage_location.resource_name:
            raise IncorrectPathError

        listed_directory = self.get_directory_contents(
            user_id=user_id, path=storage_location.parent_path
        )

        for item in listed_directory:
            if item.type == "DIRECTORY" and item.name == storage_location.resource_name:
                raise FolderAlreadyExistsError

        self.storage.put_object(storage_location.storage_key, content=b"")
        return ResourceDTO(
            path=storage_location.parent_path,
            name=storage_location.resource_name,
            type="DIRECTORY",
            size=None,
        )

    def delete_folder(self, user_id, path):
        storage_location = self.ensure_directory_exists(user_id=user_id, path=path)
        if not storage_location.resource_name:
            raise IncorrectPathError
        self.storage.delete_prefix(prefix=storage_location.storage_key)

        return ResourceDTO(
            path=storage_location.parent_path,
            name=storage_location.resource_name,
            type="DIRECTORY",
            size=None,
        )
