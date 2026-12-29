from functools import lru_cache

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError
from django.conf import settings


@lru_cache(maxsize=1)
def get_s3_client():
    return boto3.client(
        "s3",
        endpoint_url=settings.S3_ENDPOINT,
        region_name=settings.S3_REGION,
        aws_access_key_id=settings.S3_ACCESS_KEY,
        aws_secret_access_key=settings.S3_SECRET_KEY,
        config=Config(
            signature_version="s3v4",
            s3={"addressing_style": "path"},
        ),
    )


class S3Storage:
    def __init__(self, client=None, bucket_name=None):
        self.client = client if client is not None else get_s3_client()
        self.bucket_name = (
            bucket_name if bucket_name is not None else settings.S3_BUCKET
        )

    def get_objects_from_bucket_by_prefix(self, prefix, delimiter):
        return self.client.list_objects_v2(
            Bucket=self.bucket_name,
            Prefix=prefix,
            Delimiter=delimiter,
        )

    def object_exists(self, key):
        try:
            self.client.head_object(Bucket=self.bucket_name, Key=key)
            return True
        except ClientError as e:
            if e.response["Error"]["Code"] == "404":
                return False
            raise

    def put_object(self, key, content):
        return self.client.put_object(
            Bucket=self.bucket_name,
            Key=key,
            Body=content,
        )

    def upload_fileobj(self, key, content):
        return self.client.upload_fileobj(
            content,
            self.bucket_name,
            key,
        )

    def delete_object(self, key):
        return self.client.delete_object(
            Bucket=self.bucket_name,
            Key=key,
        )

    def pages_builder(self, prefix):
        paginator = self.client.get_paginator("list_objects_v2")
        return paginator.paginate(Bucket=self.bucket_name, Prefix=prefix)

    def delete_prefix(self, prefix):
        pages = self.pages_builder(prefix)

        for page in pages:
            objects = page.get("Contents", [])
            if not objects:
                continue

            keys = [{"Key": obj["Key"]} for obj in objects]

            response = self.client.delete_objects(
                Bucket=self.bucket_name,
                Delete={
                    "Objects": keys,
                    "Quiet": True,
                },
            )

            if response.get("Errors"):
                raise RuntimeError("Не удалось удалить часть объектов")

    def move_object(self, key, new_key):
        self.client.copy_object(
            Bucket=self.bucket_name,
            CopySource={"Bucket": self.bucket_name, "Key": key},
            Key=new_key,
        )
        self.delete_object(key)

    def move_prefix(self, prefix, new_prefix):
        pages = self.pages_builder(prefix)

        for page in pages:
            objects = page.get("Contents", [])
            if not objects:
                continue
            for object in objects:
                old_key = object["Key"]
                new_key = new_prefix + old_key.removeprefix(prefix)
                self.client.copy_object(
                    Bucket=self.bucket_name,
                    CopySource={"Bucket": self.bucket_name, "Key": old_key},
                    Key=new_key,
                )
        self.delete_prefix(prefix)

    def get_all_objects_by_prefix(self, prefix):
        pages = self.pages_builder(prefix)
        objects = []
        for page in pages:
            objects.extend(page.get("Contents", []))
        return objects

    def get_object(self, key):
        return self.client.get_object(Bucket=self.bucket_name, Key=key)
