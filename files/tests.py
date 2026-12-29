from unittest.mock import MagicMock

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, TestCase

from files.dto import ResourceDTO, StorageLocationDTO
from files.exceptions import IncorrectPathError, IncorrectUserIdError, TooBigStoragePath
from files.services.directory import DirectoryService
from files.services.resource import ResourceService
from files.storage.paths import StoragePathBuilder
from files.storage.s3 import S3Storage


class StoragePathBuilderTests(SimpleTestCase):
    def setUp(self):
        self.service = StoragePathBuilder()

    def test_get_prefix_by_user_id(self):
        self.assertEqual(self.service.get_prefix_by_user_id(1), "user-1-files/")
        with self.assertRaises(IncorrectUserIdError):
            self.service.get_prefix_by_user_id(0)

        with self.assertRaises(IncorrectUserIdError):
            self.service.get_prefix_by_user_id(None)

    def test_valid_paths(self):
        test_cases = {
            "": "",
            "docs/": "docs/",
            "docs/report.pdf": "docs/report.pdf",
            "docs/file0.txt": "docs/file0.txt",
            "photos/my file.jpg": "photos/my file.jpg",
        }

        for path, expected in test_cases.items():
            with self.subTest(path=path):
                self.assertEqual(
                    self.service.validate_user_path(path),
                    expected,
                )

    def test_invalid_paths(self):
        invalid_paths = [
            "/docs/",
            "docs\\file.txt",
            "docs//file.txt",
            "docs/../secret.txt",
            "docs/./file.txt",
            "docs/\tfile.txt",
            "docs/\nfile.txt",
            "\x00",
            None,
            5234,
        ]

        for path in invalid_paths:
            with self.subTest(path=path):
                with self.assertRaises(IncorrectPathError):
                    self.service.validate_user_path(path)

    def test_build_user_storage_location(self):
        test_cases = [
            (
                1,
                "",
                StorageLocationDTO(
                    user_prefix="user-1-files/",
                    parent_path="",
                    resource_name=None,
                    resource_type="DIRECTORY",
                    storage_key="user-1-files/",
                ),
            ),
            (
                2,
                "docs/",
                StorageLocationDTO(
                    user_prefix="user-2-files/",
                    parent_path="",
                    resource_name="docs",
                    resource_type="DIRECTORY",
                    storage_key="user-2-files/docs/",
                ),
            ),
            (
                3,
                "docs/message.txt",
                StorageLocationDTO(
                    user_prefix="user-3-files/",
                    parent_path="docs/",
                    resource_name="message.txt",
                    resource_type="FILE",
                    storage_key="user-3-files/docs/message.txt",
                ),
            ),
        ]

        for user_id, path, expected in test_cases:
            with self.subTest(user_id=user_id, path=path):
                self.assertEqual(
                    self.service.build_user_storage_location(
                        user_id=user_id,
                        path=path,
                    ),
                    expected,
                )

        too_big_storage_path = "a" * 1025
        with self.assertRaises(TooBigStoragePath):
            self.service.build_user_storage_location(1, too_big_storage_path)


class UploadResourceTests(TestCase):
    def setUp(self):
        self.storage = MagicMock(spec=S3Storage)
        self.storage.get_objects_from_bucket_by_prefix.return_value = {}
        self.storage.object_exists.return_value = False

        storage_location_builder = StoragePathBuilder()
        directory_service = DirectoryService(
            storage_location_builder=storage_location_builder,
            storage=self.storage,
        )
        self.resource_service = ResourceService(
            storage_location_builder=storage_location_builder,
            directory_service=directory_service,
            storage=self.storage,
        )

    def test_upload_resources_uploads_file_and_returns_resource(self):
        uploaded_file = SimpleUploadedFile(
            "hello.txt",
            b"hello",
            content_type="text/plain",
        )

        result = self.resource_service.upload_resources(
            user_id=1,
            target_path="",
            content=[uploaded_file],
        )

        self.storage.get_objects_from_bucket_by_prefix.assert_called_once_with(
            prefix="user-1-files/",
            delimiter="/",
        )
        self.storage.object_exists.assert_called_once_with("user-1-files/hello.txt")
        self.storage.upload_fileobj.assert_called_once_with(
            key="user-1-files/hello.txt",
            content=uploaded_file,
        )
        self.assertEqual(
            result,
            [
                ResourceDTO(
                    path="",
                    name="hello.txt",
                    type="FILE",
                    size=5,
                )
            ],
        )


class MoveResourceTests(TestCase):
    def setUp(self):
        self.storage = MagicMock(spec=S3Storage)
        self.storage.get_objects_from_bucket_by_prefix.return_value = {}
        self.storage.object_exists.return_value = False

        storage_location_builder = StoragePathBuilder()
        directory_service = DirectoryService(
            storage_location_builder=storage_location_builder,
            storage=self.storage,
        )
        self.resource_service = ResourceService(
            storage_location_builder=storage_location_builder,
            directory_service=directory_service,
            storage=self.storage,
        )

    def test_move_resource_moves_file(self):
        source_resource = ResourceDTO(
            path="",
            name="hello.txt",
            type="FILE",
            size=5,
        )
        moved_resource = ResourceDTO(
            path="",
            name="renamed.txt",
            type="FILE",
            size=5,
        )
        self.resource_service.get_resource = MagicMock(
            side_effect=[source_resource, source_resource, moved_resource]
        )

        result = self.resource_service.move_resource(
            user_id=1,
            path="hello.txt",
            target_path="renamed.txt",
        )

        self.storage.move_object.assert_called_once_with(
            key="user-1-files/hello.txt",
            new_key="user-1-files/renamed.txt",
        )
        self.assertEqual(result, moved_resource)
