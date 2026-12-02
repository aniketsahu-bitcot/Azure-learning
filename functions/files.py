import logging

import azure.functions as func

from functions.http_utils import handle_errors, json_response
from functions.storage import download_blob, list_blobs, upload_blob

files_bp = func.Blueprint()


@files_bp.route(route="files/{filename}", methods=["PUT"])
@handle_errors
def write_file(req: func.HttpRequest) -> func.HttpResponse:
    filename = req.route_params.get("filename")
    upload_blob(filename, req.get_body())
    logging.info(f"Uploaded blob '{filename}'")
    return json_response({"filename": filename, "status": "uploaded"}, 201)


@files_bp.route(route="files/{filename}", methods=["GET"])
@handle_errors
def read_file(req: func.HttpRequest) -> func.HttpResponse:
    filename = req.route_params.get("filename")
    content = download_blob(filename)

    if content is None:
        logging.warning(f"Blob '{filename}' not found")
        return json_response({"error": "File not found"}, 404)

    logging.info(f"Read blob '{filename}'")
    return func.HttpResponse(content, status_code=200, mimetype="application/octet-stream")


@files_bp.route(route="files", methods=["GET"])
@handle_errors
def list_files(req: func.HttpRequest) -> func.HttpResponse:
    blobs = list_blobs()
    logging.info(f"Listed {len(blobs)} blob(s)")
    return json_response(blobs)
