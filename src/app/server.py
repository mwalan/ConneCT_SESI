
import os
import sys
import json
import shutil
import aiofiles
from uuid import uuid4
from datetime import date

from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse
import uvicorn

import fitz # PyMuPDF

# add the project root to PYTHONPATH
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from src.core.queue import huey_add_validation_task, huey_get_result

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
    # async with aiofiles.open(file_path, "wb") as out_file:
    #     image_content = await image.read()
    #     await out_file.write(image_content)

    extensao = file_path.split('.')[-1].lower()
    if extensao in ['jpg', 'jpeg', 'png', 'gif', 'bmp']:
        print(f"Detectado arquivo de imagem: {file_path}")
        try:
            async with aiofiles.open(file_path, "wb") as out_file:
                image_content = await image.read()
                await out_file.write(image_content)
        except Exception as e:
            print(f"Ocorreu um erro ao processar a imagem: {e}")

    elif extensao == 'pdf':
        print(f"Detectado arquivo PDF: {file_path}")
        try:
        # Abre o documento PDF com PyMuPDF
            image_content = fitz.open(file_path)
            print(f"PDF aberto com sucesso. Número de páginas: {len(image_content)}")
        except Exception as e:
            print(f"Ocorreu um erro ao processar o PDF: {e}")

    # Add job to queue
    # ValidationQueue.add(request_uuid, image_content, document_data)
    task_info = huey_add_validation_task(image_content, document_data)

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
