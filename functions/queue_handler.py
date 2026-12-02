import json
import logging

import azure.functions as func

from functions.http_utils import handle_errors, json_response
from functions.queue_storage import get_queue_client, send_queue_message

queue_bp = func.Blueprint()

QUEUE_NAME = "incoming-queue"


@queue_bp.route(route="queue-messages", methods=["POST"])
@handle_errors
def enqueue_message(req: func.HttpRequest) -> func.HttpResponse:
    try:
        data = req.get_json()
    except ValueError:
        return json_response({"error": "Request body must be valid JSON"}, 400)

    send_queue_message(QUEUE_NAME, json.dumps(data))
    return json_response({"status": "queued"}, 202)


@queue_bp.timer_trigger(schedule="0 */1 * * * *", arg_name="timer", run_on_startup=False)
def process_queue_message(timer: func.TimerRequest) -> None:
    try:
        client = get_queue_client(QUEUE_NAME)
        messages = client.receive_messages(messages_per_page=32, visibility_timeout=60)
    except Exception:
        logging.exception("Failed to receive messages from queue; will retry next run")
        return

    for message in messages:
        try:
            logging.info(
                "Queue message processed\n"
                f"Body: {message.content}\n"
                f"ID: {message.id}"
            )
            client.delete_message(message)
        except Exception:
            logging.exception(f"Failed to process queue message {message.id}; will retry")
