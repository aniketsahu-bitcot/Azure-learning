import os

from azure.core.credentials import AzureKeyCredential
from azure.eventgrid import EventGridEvent, EventGridPublisherClient

_client = None


def get_client() -> EventGridPublisherClient:
    global _client
    if _client is None:
        endpoint = os.environ["EVENTGRID_TOPIC_ENDPOINT"]
        key = os.environ["EVENTGRID_TOPIC_KEY"]
        _client = EventGridPublisherClient(
            endpoint,
            AzureKeyCredential(key),
            retry_total=3,
            retry_backoff_factor=0.5,
            connection_timeout=10,
            read_timeout=30,
        )
    return _client


def publish_event(event_type: str, subject: str, data: dict) -> None:
    client = get_client()
    event = EventGridEvent(
        event_type=event_type,
        subject=subject,
        data=data,
        data_version="1.0",
    )
    client.send(event)
