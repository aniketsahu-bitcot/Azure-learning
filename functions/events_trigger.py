import logging
import traceback

import azure.functions as func

from functions.storage import upload_blob

events_bp = func.Blueprint()


@events_bp.event_grid_trigger(arg_name="event")
def handle_book_added(event: func.EventGridEvent):
    try:
        data = event.get_json()
        logging.info(
            "Event Grid trigger received event\n"
            f"Type: {event.event_type}\n"
            f"Subject: {event.subject}\n"
            f"Data: {data}"
        )
        upload_blob(f"debug/event-success-{event.id}.txt", str(data).encode("utf-8"))
    except Exception:
        upload_blob(f"debug/event-error-{event.id}.txt", traceback.format_exc().encode("utf-8"))
        raise
