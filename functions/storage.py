import os

from azure.core.exceptions import ResourceNotFoundError
from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobServiceClient

CONTAINER_NAME = os.environ.get("BLOB_CONTAINER_NAME", "files")

_RETRY_OPTIONS = {
    "retry_total": 3,
    "retry_backoff_factor": 0.5,
    "connection_timeout": 10,
    "read_timeout": 30,
}

_service_client = None


def get_container_client():
    global _service_client
    if _service_client is None:
        connection_string = os.environ.get("AzureWebJobsStorage")
        if connection_string:
            _service_client = BlobServiceClient.from_connection_string(connection_string, **_RETRY_OPTIONS)
        else:
            account_url = os.environ["AzureWebJobsStorage__blobServiceUri"]
            client_id = os.environ.get("AzureWebJobsStorage__clientId")
            credential = (
                DefaultAzureCredential(managed_identity_client_id=client_id)
                if client_id
                else DefaultAzureCredential()
            )
            _service_client = BlobServiceClient(account_url, credential=credential, **_RETRY_OPTIONS)

    container_client = _service_client.get_container_client(CONTAINER_NAME)
    if not container_client.exists():
        container_client.create_container()

    return container_client


def upload_blob(blob_name: str, data: bytes) -> None:
    container_client = get_container_client()
    container_client.upload_blob(name=blob_name, data=data, overwrite=True)


def download_blob(blob_name: str) -> bytes:
    container_client = get_container_client()
    try:
        return container_client.download_blob(blob_name).readall()
    except ResourceNotFoundError:
        return None


def list_blobs() -> list[str]:
    container_client = get_container_client()
    return [blob.name for blob in container_client.list_blobs()]
