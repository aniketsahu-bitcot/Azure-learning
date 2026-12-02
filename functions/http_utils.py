import json
import logging
from functools import wraps

import azure.functions as func


def json_response(data, status_code=200):
    return func.HttpResponse(
        json.dumps(data),
        status_code=status_code,
        mimetype="application/json",
    )


def handle_errors(fn):
    @wraps(fn)
    def wrapper(req: func.HttpRequest) -> func.HttpResponse:
        try:
            return fn(req)
        except Exception:
            logging.exception(f"Unhandled error in '{fn.__name__}'")
            return json_response({"error": "Internal server error"}, 500)

    return wrapper
