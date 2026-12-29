from typing import Any, Literal

from pydantic import BaseModel, Field


class ResourceDTO(BaseModel):
    path: str
    name: str
    type: Literal["FILE", "DIRECTORY"]
    size: int | None = Field(default=None, ge=0)


class StorageLocationDTO(BaseModel):
    user_prefix: str
    parent_path: str
    resource_name: str | None
    resource_type: Literal["FILE", "DIRECTORY"]
    storage_key: str


class PreparedUploadFileDTO(BaseModel):
    file_object: Any
    file_location: StorageLocationDTO
    content_type: str | None
    size: int = Field(ge=0)


class DownloadDTO(BaseModel):
    file_object: Any
    filename: str
    size: int | None = Field(default=None, ge=0)
    content_type: str = "application/octet-stream"
