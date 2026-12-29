from django.urls import path

from files.views.directory import DirectoryViewSet
from files.views.resource import ResourceViewSet

directory_view = DirectoryViewSet.as_view(
    {
        "get": "list_directory",
        "post": "create_directory",
    }
)


resource_view = ResourceViewSet.as_view(
    {
        "get": "get_resource",
        "post": "upload_resource",
        "delete": "delete_resource",
    }
)

resource_move_view = ResourceViewSet.as_view(
    {
        "post": "move_resource",
    }
)

resource_search_view = ResourceViewSet.as_view(
    {
        "get": "search_resource",
    }
)

resource_download_view = ResourceViewSet.as_view(
    {
        "get": "download_resource",
    }
)

urlpatterns = [
    path("directory", directory_view),
    path("resource", resource_view),
    path("resource/move", resource_move_view),
    path("resource/search", resource_search_view),
    path("resource/download", resource_download_view),
]
