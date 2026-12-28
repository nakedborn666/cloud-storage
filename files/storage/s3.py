import os

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError


class S3Storage:
    def get_s3_client(self):
        return boto3.client(
            "s3",
            endpoint_url=os.environ["S3_ENDPOINT"],
            region_name=os.environ["S3_REGION"],
            aws_access_key_id=os.environ["MINIO_ROOT_USER"],
            aws_secret_access_key=os.environ["MINIO_ROOT_PASSWORD"],
            config=Config(
                signature_version="s3v4",
                s3={"addressing_style": "path"},
            ),
        )

    def get_objects_from_bucket_by_prefix(self, prefix, delimiter):
        client = self.get_s3_client()
        bucket_name = os.environ["S3_BUCKET"]
        return client.list_objects_v2(
            Bucket=bucket_name, Prefix=prefix, Delimiter=delimiter
        )

    def object_exists(self, key):
        client = self.get_s3_client()
        bucket_name = os.environ["S3_BUCKET"]
        try:
            result = client.head_object(Bucket=bucket_name, Key=key)
            if result:
                return True
        except ClientError as e:
            if e.response["Error"]["Code"] == "404":
                return False
            else:
                raise

    def put_object(self, key, content):
        client = self.get_s3_client()
        bucket_name = os.environ["S3_BUCKET"]
        return client.put_object(Bucket=bucket_name, Key=key, Body=content)

    def upload_fileobj(self, key, content):
        client = self.get_s3_client()
        bucket_name = os.environ["S3_BUCKET"]
        return client.upload_fileobj(content, bucket_name, key)

    def delete_object(self, key):
        client = self.get_s3_client()
        bucket_name = os.environ["S3_BUCKET"]
        return client.delete_object(Bucket=bucket_name, Key=key)
