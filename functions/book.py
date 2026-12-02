import logging
from uuid import uuid4

import azure.functions as func

from functions.eventgrid_publisher import publish_event
from functions.http_utils import handle_errors, json_response

books_bp = func.Blueprint()
books = {}


@books_bp.route(route="books", methods=["POST"])
@handle_errors
def add_book(req: func.HttpRequest) -> func.HttpResponse:
    try:
        data = req.get_json()
    except ValueError:
        return json_response({"error": "Request body must be valid JSON"}, 400)

    if not isinstance(data, dict):
        return json_response({"error": "Request body must be a JSON object"}, 400)

    title = data.get("title")
    author = data.get("author")

    if not title or not author:
        return json_response({"error": "Provide both title and author"}, 400)

    book = {
        "id": str(uuid4()),
        "title": title,
        "author": author,
        "status": "planned",
    }

    books[book["id"]] = book
    logging.info(f"Added book '{book['id']}' ({title} by {author})")

    try:
        publish_event("Books.BookAdded", f"books/{book['id']}", book)
    except Exception:
        logging.exception(f"Failed to publish Books.BookAdded event for '{book['id']}'")

    return json_response(book, 201)


@books_bp.route(route="books", methods=["GET"])
@handle_errors
def list_books(req: func.HttpRequest) -> func.HttpResponse:
    logging.info(f"Listed {len(books)} book(s)")
    return json_response(list(books.values()))


@books_bp.route(route="books/{book_id}", methods=["GET"])
@handle_errors
def get_book(req: func.HttpRequest) -> func.HttpResponse:
    book_id = req.route_params.get("book_id")
    book = books.get(book_id)

    if not book:
        logging.warning(f"Book '{book_id}' not found")
        return json_response({"error": "Book not found"}, 404)

    return json_response(book)


@books_bp.route(route="books/{book_id}/status", methods=["PATCH"])
@handle_errors
def update_book_status(req: func.HttpRequest) -> func.HttpResponse:
    book_id = req.route_params.get("book_id")
    book = books.get(book_id)

    if not book:
        logging.warning(f"Book '{book_id}' not found")
        return json_response({"error": "Book not found"}, 404)

    try:
        data = req.get_json()
    except ValueError:
        return json_response({"error": "Request body must be valid JSON"}, 400)

    if not isinstance(data, dict):
        return json_response({"error": "Request body must be a JSON object"}, 400)

    status = data.get("status")
    allowed_statuses = ["planned", "reading", "finished"]

    if status not in allowed_statuses:
        return json_response(
            {"error": "Status must be planned, reading, or finished"},
            400,
        )

    book["status"] = status
    logging.info(f"Updated book '{book_id}' status to '{status}'")
    return json_response(book)