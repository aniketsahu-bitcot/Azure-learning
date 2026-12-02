import logging
from urllib.parse import urlparse

import azure.functions as func

from functions.storage import CONTAINER_NAME, download_blob

triggers_bp = func.Blueprint()


@triggers_bp.event_grid_trigger(arg_name="event")
def process_uploaded_file(event: func.EventGridEvent):
    data = event.get_json()
    blob_url = data["url"]
    blob_name = urlparse(blob_url).path.split(f"/{CONTAINER_NAME}/", 1)[-1]

    content = download_blob(blob_name)
    size = len(content) if content else 0

    logging.info(
        "Blob-created event processed\n"
        f"Name: {blob_name}\n"
        f"Size: {size} bytes"
    )
