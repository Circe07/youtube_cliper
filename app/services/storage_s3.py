from pathlib import Path

import boto3


class S3Storage:
    def __init__(self, bucket: str, region_name: str) -> None:
        self.bucket = bucket
        self._client = boto3.client("s3", region_name=region_name)

    def upload_file(self, local_path: str, key: str) -> str:
        path = Path(local_path)
        self._client.upload_file(str(path), self.bucket, key)
        return f"s3://{self.bucket}/{key}"

    def generate_presigned_url(self, key: str, expires_in: int = 3600) -> str:
        return self._client.generate_presigned_url(
            ClientMethod="get_object",
            Params={"Bucket": self.bucket, "Key": key},
            ExpiresIn=expires_in,
        )
