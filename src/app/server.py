
import sys
sys.path.append("C:/Users/Windows/Desktop/workspace/ConneCT_SESI")


import fitz  # PyMuPDF
import uvicorn
from fastapi.responses import JSONResponse
from fastapi import FastAPI, UploadFile, File, Form
from datetime import date
from uuid import uuid4
import aiofiles
import shutil
import json
import os
from src.core.queue import huey_add_validation_task, huey_get_result


# add the project root to PYTHONPATH
sys.path.append(os.path.abspath(os.path.join(
    os.path.dirname(__file__), '..', '..')))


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

    # Async save image
    file_path = os.path.join(request_dir, image.filename)
    img_bytes = await image.read()

    # async with aiofiles.open(file_path, "wb") as out_file:
    #     image_content = await image.read()
    #     await out_file.write(image_content)

    # Add job to queue
    # ValidationQueue.add(request_uuid, image_content, document_data)
    task_info = huey_add_validation_task(img_bytes, file_path, document_data)

    # answer with the request id
    return JSONResponse({
        "uuid": task_info.id
    })


@app.post("/result/")
async def result(
    json_data: str = Form(...)
):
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
        request_uuid = data_dict['uuid']
    except (json.JSONDecodeError, KeyError):
        return {"error": "Invalid JSON"}

    # Get the job status
    # response = ValidationQueue.get_result(request_uuid)
    response = huey_get_result(request_uuid)

    # Return the result
    return JSONResponse(response)


if __name__ == "__main__":
    uvicorn.run("server:app", host="127.0.0.1", port=8000, reload=True)
