import json
import mimetypes
import os
import shutil
import sys
from datetime import date
from io import BytesIO
from uuid import uuid4

import aiofiles
import fitz  # PyMuPDF
import uvicorn
from fastapi import FastAPI, File, Form, UploadFile
from fastapi.responses import JSONResponse

from src.core.config import Config
from src.core.queue import huey_add_validation_task, huey_get_result, task_calculate_discount

# add the project root to PYTHONPATH
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))


app = FastAPI()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.post("/validate/")
async def validate(
    document_data: str = Form(...),
    image: UploadFile = File(...),
):
    """Add a new document in the analysis queue .

    Inputs:
        - document_data: JSON {
            "type": ["RG", "CNH", etc.],
            "form_data": {
                "nome": "Jose da Silva",
                "rg": "123.123-12",
                ...
            }
        }
        - image: form-data/multipart (bytes)

    Outputs:
        - response: JSON  {
            "uuid": "123123213",
        }

        or

        response: JSON  {
            "error": "error message",
        }
    """

    # Parse JSON string into dict
    try:
        document_data = json.loads(document_data)
    except json.JSONDecodeError:
        return {"error": "Invalid JSON"}

    # cria um identificador para a requisicao usando a data atual e
    # um uuid aleatorio
    today_str = date.today().strftime("%Y%m%d")
    request_uuid = f"{today_str}{uuid4()}"

    # cria uma pasta para a requisicao
    request_dir = f"{UPLOAD_DIR}/{request_uuid}/"
    try:
        os.makedirs(request_dir)
    except OSError:  # FileExistsError and PermissionError are subclasses of OSError
        return {"error": "Failed when storing the request data."}

    # le os bytes que compoe o arquivo
    file_bytes = await image.read()
    file_obj = BytesIO(file_bytes)
    file_obj.name = image.filename

    # descobre o tipo do arquivo (pdf, png, etc.)
    mime = mimetypes.guess_type(image.filename)
    mime_type = mime[0] or "application/octet-stream"

    # Add job to queue
    config = Config.load("data/config.yaml")
    task_info = huey_add_validation_task(config, file_obj, mime_type, document_data)

    # answer with the request id
    return JSONResponse({"uuid": task_info.id})


@app.post("/result/")
async def result(json_data: str = Form(...)):
    """Check if the job is done and returns the result if it is.

    Inputs:
        - uuid: uuid

    Outputs:
        - response: JSON  {
            "status": "done",
            "result": ["ilegible",
                        "valid",
                        "wrong document",
                        "minor mismatches",
                        "invalid"],
            "details": {
                "name": {
                    "expected": "Jose Souza",
                    "read": "José de Souza",
                    "status": "mismatch"
                },
            ....
            }
        }

        or

        response: JSON  {
            "status": "not ready.",
        }
    """

    # Parse JSON string into dict
    try:
        data_dict = json.loads(json_data)
        request_uuid = data_dict["uuid"]
    except (json.JSONDecodeError, KeyError):
        return {"error": "Invalid JSON"}

    # Get the job status
    # response = ValidationQueue.get_result(request_uuid)
    response = huey_get_result(request_uuid)

    # Return the result
    return JSONResponse(response)


@app.post("/discount/")
async def request_discount(image: UploadFile = File(...)):
    """Recebe uma imagem de crachá/doc e calcula o desconto elegível"""
    file_bytes = await image.read()
    mime_type = image.content_type or "image/jpeg"
    
    config = Config.load("data/config.yaml")
    
    # Envia para o worker processar
    task = task_calculate_discount(config, file_bytes, mime_type)
    
    return JSONResponse({"uuid": task.id})


if __name__ == "__main__":
    uvicorn.run("src.app.server:app", host="0.0.0.0", port=8000)
