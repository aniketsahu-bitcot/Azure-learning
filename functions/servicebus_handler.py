import json
import logging
import os

import azure.functions as func
from azure.servicebus import ServiceBusClient, ServiceBusMessage

from functions.http_utils import handle_errors, json_response

servicebus_bp = func.Blueprint()

SERVICE_BUS_QUEUE_NAME = "sb-incoming-queue"


def _get_client() -> ServiceBusClient:
    connection_string = os.environ["ServiceBusConnection"]
    return ServiceBusClient.from_connection_string(
        connection_string,
        retry_total=3,
        retry_backoff_factor=0.5,
        socket_timeout=30,
    )


@servicebus_bp.route(route="service-bus-messages", methods=["POST"])
@handle_errors
def send_service_bus_message(req: func.HttpRequest) -> func.HttpResponse:
    try:
        data = req.get_json()
    except ValueError:
        return json_response({"error": "Request body must be valid JSON"}, 400)

    with _get_client() as client:
        with client.get_queue_sender(SERVICE_BUS_QUEUE_NAME) as sender:
            sender.send_messages(ServiceBusMessage(json.dumps(data)))

    return json_response({"status": "sent"}, 202)


@servicebus_bp.service_bus_queue_trigger(
    arg_name="msg",
    queue_name=SERVICE_BUS_QUEUE_NAME,
    connection="ServiceBusConnection",
)
def process_service_bus_message(msg: func.ServiceBusMessage):
    try:
        logging.info(
            "Service Bus queue trigger processed message\n"
            f"Body: {msg.get_body().decode('utf-8')}\n"
            f"Message ID: {msg.message_id}"
        )
    except Exception:
        logging.exception(f"Failed to process Service Bus message {msg.message_id}")
        raise
