import os
import boto3
from botocore.exceptions import ClientError

AWS_ACCESS_KEY = os.getenv("AWS_ACCESS_KEY_ID", "")
AWS_SECRET_KEY = os.getenv("AWS_SECRET_ACCESS_KEY", "")
S3_BUCKET = os.getenv("S3_BUCKET", "sakura-market-images")
S3_REGION = os.getenv("S3_REGION", "us-east-1")


def get_s3_client():
    if not AWS_ACCESS_KEY or not AWS_SECRET_KEY:
        return None
    return boto3.client(
        "s3",
        aws_access_key_id=AWS_ACCESS_KEY,
        aws_secret_access_key=AWS_SECRET_KEY,
        region_name=S3_REGION,
    )


def upload_image(file_bytes: bytes, filename: str) -> str | None:
    client = get_s3_client()
    if not client:
        return None

    key = f"products/{filename}"
    try:
        client.put_object(Bucket=S3_BUCKET, Key=key, Body=file_bytes, ContentType="image/jpeg")
        return f"https://{S3_BUCKET}.s3.{S3_REGION}.amazonaws.com/{key}"
    except ClientError:
        return None
