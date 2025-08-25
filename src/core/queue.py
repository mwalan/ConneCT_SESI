
import io

from huey.api import Result
from huey import RedisHuey

from PIL import Image
import fitz  # PyMuPDF
# import pymupdf

from src.core.validator import Validator


huey_conn = RedisHuey("ValidatorQueue", url="redis://localhost")


@huey_conn.task()
def huey_add_validation_task(img_bytes, file_path, document_data):

    extensao = file_path.split('.')[-1].lower()
    if extensao in ['jpg', 'jpeg', 'png', 'gif', 'bmp']:
        print(f"Detectado arquivo de imagem: {file_path}")
        img = Image.open(io.BytesIO(img_bytes))

        # try:
        # async with aiofiles.open(file_path, "wb") as out_file:
        #     image_content = await image.read()
        #     await out_file.write(image_content)
        # except Exception as e:
        #    print(f"Ocorreu um erro ao processar a imagem: {e}")

    elif extensao == 'pdf':
        # print(f"Detectado arquivo PDF: {file_path}")
        pdf = fitz.open(stream=io.BytesIO(img_bytes))
        # Get the first page
        page = pdf[0]
        # Extract the image list from the page
        images = page.get_images(full=True)
        # Take the first image (if there's at least one)
        xref = images[0][0]  # xref of the image
        # Extract the image bytes
        base_image = pdf.extract_image(xref)
        image_bytes = base_image["image"]
        # Open with PIL
        img = Image.open(io.BytesIO(image_bytes))
        # Optional: convert to RGB to avoid issues with transparency/CMYK
        img = img.convert("RGB")
        # try:
        # Abre o documento PDF com PyMuPDF
        #    print(
        #        f"PDF aberto com sucesso. Número de páginas: {len(image_content)}")
        # except Exception as e:
        #    print(f"Ocorreu um erro ao processar o PDF: {e}")
    else:
        raise Exception(
            f"Arquivo não parece ser uma imagem. Extensão: {extensao}.")

    result = Validator.validate(img, document_data)
    result['status'] = 'done'
    return result


def huey_get_result(task_id: str) -> Result:
    result: Result = huey_conn.result(task_id)

    if result is None:
        return {
            "uuid": task_id,
            "status": "not ready"
        }
    else:
        result['uuid'] = task_id
        return result


class DummyQueue:
    _jobs = {}

    @staticmethod
    def add(uuid, image, document_data):
        """Adiciona os dados na fila de trabalho"""
        DummyQueue._jobs[uuid] = {
            "image": image,
            "document_data": document_data
        }

    @staticmethod
    def get():
        """Obtem trabalho, se existir algum"""
        return None

    @staticmethod
    def close(uuid, result):
        """Finaliza uma tarefa com um determinado resultado"""

    @staticmethod
    def get_result(uuid):
        """Retorna o status de uma tarefa ou um status de nao concluido."""
        if uuid not in DummyQueue._jobs:
            return {"error": "uuid not found."}

        data = DummyQueue._jobs[uuid]
        result = Validator.validate(data['image'], data['document_data'])

        result['status'] = 'done'
        result['uuid'] = uuid

        return result
