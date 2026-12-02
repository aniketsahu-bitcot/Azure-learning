import azure.functions as func
import datetime
import json
import logging
from functions.book import books_bp
from functions.events_trigger import events_bp
from functions.files import files_bp
from functions.queue_handler import queue_bp
from functions.servicebus_handler import servicebus_bp
from functions.triggers import triggers_bp

app = func.FunctionApp()

app.register_functions(books_bp)
app.register_functions(files_bp)
app.register_functions(triggers_bp)
app.register_functions(queue_bp)
app.register_functions(servicebus_bp)
app.register_functions(events_bp)

@app.route(route="HelloFunction", auth_level=func.AuthLevel.ANONYMOUS)
def HelloFunction(req: func.HttpRequest) -> func.HttpResponse:
    logging.info('Python HTTP trigger function processed a request.')

    name = req.params.get('name')
    if not name:
        try:
            req_body = req.get_json()
        except ValueError:
            pass
        else:
            name = req_body.get('name')

    if name:
        return func.HttpResponse(f"Hello, {name}. This HTTP triggered function executed successfully.")
    else:
        return func.HttpResponse(
             "This HTTP triggered function executed successfully. Pass a name in the query string or in the request body for a personalized response.",
             status_code=200
        )
