import json

import boto3


class SqsQueueClient:
    def __init__(self, queue_url: str, region_name: str) -> None:
        self.queue_url = queue_url
        self._client = boto3.client("sqs", region_name=region_name)

    def publish(self, message: dict[str, str]) -> None:
        self._client.send_message(QueueUrl=self.queue_url, MessageBody=json.dumps(message))

    def receive_messages(self, max_number: int = 1, wait_seconds: int = 10) -> list[dict]:
        response = self._client.receive_message(
            QueueUrl=self.queue_url,
            MaxNumberOfMessages=max_number,
            WaitTimeSeconds=wait_seconds,
        )
        return response.get("Messages", [])

    def delete_message(self, receipt_handle: str) -> None:
        self._client.delete_message(QueueUrl=self.queue_url, ReceiptHandle=receipt_handle)
