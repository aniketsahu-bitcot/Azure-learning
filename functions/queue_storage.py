import os

from azure.core.exceptions import ResourceExistsError
from azure.identity import DefaultAzureCredential
from azure.storage.queue import QueueClient

_RETRY_OPTIONS = {
    "retry_total": 3,
    "retry_backoff_factor": 0.5,
    "connection_timeout": 10,
    "read_timeout": 30,
}

_queue_clients = {}


def _get_credential():
    client_id = os.environ.get("AzureWebJobsStorage__clientId")
    return (
        DefaultAzureCredential(managed_identity_client_id=client_id)
        if client_id
        else DefaultAzureCredential()
    )


def get_queue_client(queue_name: str) -> QueueClient:
    if queue_name in _queue_clients:
        return _queue_clients[queue_name]

    connection_string = os.environ.get("AzureWebJobsStorage")
    if connection_string:
        client = QueueClient.from_connection_string(connection_string, queue_name, **_RETRY_OPTIONS)
    else:
        account_url = os.environ["AzureWebJobsStorage__queueServiceUri"]
        client = QueueClient(account_url, queue_name, credential=_get_credential(), **_RETRY_OPTIONS)

    try:
        client.create_queue()
    except ResourceExistsError:
        pass

    _queue_clients[queue_name] = client
    return client


def send_queue_message(queue_name: str, content: str) -> None:
    client = get_queue_client(queue_name)
    client.send_message(content)
