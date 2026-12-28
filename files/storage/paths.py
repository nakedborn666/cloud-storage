from files.dto import StorageLocationDTO
from files.exceptions import IncorrectPathError, IncorrectUserIdError, TooBigStoragePath


class StoragePathBuilder:
    def get_prefix_by_user_id(self, user_id):
        if type(user_id) is int and user_id > 0:
            return f"user-{user_id}-files/"
        raise IncorrectUserIdError

    def validate_user_path(self, path):
        if not isinstance(path, str):
            raise IncorrectPathError
        if path == "":
            return ""
        if not path.isprintable():
            raise IncorrectPathError
        if "\\" in path:
            raise IncorrectPathError
        if path[0] == "/":
            raise IncorrectPathError
        if "//" in path:
            raise IncorrectPathError
        split_path = path.split("/")
        for elem in split_path:
            if elem == "." or elem == "..":
                raise IncorrectPathError
        return path

    def build_user_storage_location(self, user_id, path):
        prefix = self.get_prefix_by_user_id(user_id)
        valid_path = self.validate_user_path(path)
        storage_key = prefix + valid_path

        if len(storage_key.encode("utf-8")) > 1024:
            raise TooBigStoragePath

        storage_path_segments = valid_path.rstrip("/").split("/")
        parent_segments = storage_path_segments[:-1]
        resource_name = None if not valid_path else storage_path_segments[-1]
        parent_path = (
            "/".join(storage_path_segments[:-1]) + "/" if parent_segments else ""
        )
        resource_type = (
            "DIRECTORY" if valid_path == "" or valid_path.endswith("/") else "FILE"
        )
        return StorageLocationDTO(
            user_prefix=prefix,
            parent_path=parent_path,
            resource_name=resource_name,
            resource_type=resource_type,
            storage_key=storage_key,
        )
