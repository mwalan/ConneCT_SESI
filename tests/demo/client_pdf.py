import os
import sys
import json
import time
import requests
from PIL import Image
import fitz # PyMuPDF

URL = "http://127.0.0.1:8000"
VALIDATION_ENDPOINT = URL + "/validate/"
RESULT_ENDPOINT = URL + "/result/"
# IMAGE_PATH = "data/docs-web/cnh2.jpg"  # assumes you're running from the project root
IMAGE_PATH = "data/docs-web/cnh/cnh3.jpg"  # assumes you're running from the project root


def send_new_analysis(img_name: str,
                      img_ext: str,
                      img_bytes,
                      document_data: dict):
    files = {
        "image": (img_name, img_bytes, f"image/{img_ext}")
    }

    data = {
        "document_data": json.dumps(document_data)
    }

    response = requests.post(VALIDATION_ENDPOINT, files=files, data=data, timeout=5)
    response = response.json()
    return response['uuid']


def get_analysis_result(request_uuid: str):
    data = json.dumps({"uuid": request_uuid})

    while True:
        print("Asking for result")
        response = requests.post(RESULT_ENDPOINT, data={"json_data": data}, timeout=5)

        try:
            response = response.json()
        except requests.exceptions.JSONDecodeError:
            print("Error: Failed to decode json from response: ", response.__dict__)
            sys.exit(0)

        if response['status'] == 'done':
            break
        else:
            print("Job is not ready:", response)
            time.sleep(1)

    return response



def abrir_arquivo(path):
    """
    Tenta abrir um arquivo como imagem ou PDF e o envia para a função de processamento
    apropriada.

    Args:
        caminho_arquivo (str): O caminho para o arquivo a ser processado.
    """
    if not os.path.exists(path):
        print(f"Erro: O arquivo '{path}' não foi encontrado.")
        return

    extensao = path.split('.')[-1].lower()

    if extensao in ['jpg', 'jpeg', 'png', 'gif', 'bmp']:
        print(f"Detectado arquivo de imagem: {path}")
        try:
        # Abre a imagem usando Pillow
            with Image.open(path) as img:
                print(f"Imagem aberta com sucesso. Formato: {img.format}, Tamanho: {img.size}")
                # Coloque aqui o código que você deseja executar com a imagem
                # Por exemplo, exibir a imagem
                return img
                # Ou obter os dados da imagem (pixels)
                # dados_pixels = list(img.getdata())
                # print(f"Primeiros 10 pixels: {dados_pixels[:10]}")
        except Exception as e:
            print(f"Ocorreu um erro ao processar a imagem: {e}")

    elif extensao == 'pdf':
        print(f"Detectado arquivo PDF: {path}")
        try:
        # Abre o documento PDF com PyMuPDF
            documento = fitz.open(path)
            print(f"PDF aberto com sucesso. Número de páginas: {len(documento)}")
            return documento
        except Exception as e:
            print(f"Ocorreu um erro ao processar o PDF: {e}")
    
    else:
        print(f"Erro: O formato do arquivo '{extensao}' não é suportado.")

def main():
    # read a sample image
    img_path = os.path.basename(IMAGE_PATH)
    _, img_ext = os.path.splitext(img_path)
    img_ext = img_ext.lstrip('.')  # remove the '.' in the extension
    # with open(IMAGE_PATH, "rb") as f:
    #     image_bytes = f.read()
    image_bytes = abrir_arquivo(img_path)
    # create a document data
    document_data = {
        "type": "rg",
        "form_data": {
                "Nome Completo": "ANA PAULA DE MATOS MOTA",
                "Data de Nascimento": "13/09/1977",
                "RG": "360823750",
        }
    }

    # send a request
    request_uuid = send_new_analysis(img_path, img_ext, image_bytes, document_data)
    print(f"\n> Received the uuid: {request_uuid}")

    # wait a little
    time.sleep(1)

    # print the result of the analysis
    result = get_analysis_result(request_uuid)
    print("\n> Result of the analysis:\n", result)


if __name__ == "__main__":
    main()

