import os
import sys
import json
import time
import requests

URL = "http://127.0.0.1:8000"
VALIDATION_ENDPOINT = URL + "/validate/"
RESULT_ENDPOINT = URL + "/result/"
#IMAGE_PATH = "data/docs-web/contracheque/contracheque.jpg"  # assumes you're running from the project root
#IMAGE_PATH = "data/docs-web/certidao_nascimento/CertidaoNascimentoExemplo.jpg"  # assumes you're running from the project root
IMAGE_PATH = "data/docs-web/cnh/cnh_exemplo.jpg"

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
    print("response:", response)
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


def main():
    # read a sample image
    img_path = os.path.basename(IMAGE_PATH)
    _, img_ext = os.path.splitext(img_path)
    img_ext = img_ext.lstrip('.')  # remove the '.' in the extension
    with open(IMAGE_PATH, "rb") as f:
        image_bytes = f.read()

    # create a document data
    document_data = {
        "type": "CPF",
        "form_data": {
                "Nome Completo": "MIQUEIAS JONATAS DE LIRA SILVA",
                "CPF": "09835218404",
        }
    }
    # document_data = {
    #     "type": "certidao de nascimento",
    #     "form_data": {
    #             "Nome Completo": "max wolf filho",
    #             "Data de Nascimento": "29/07/1911",
    #             "Numero da Certidao de Nascimento": "08540701551911100010044000010784",
    #             "Data de Emissao": "28/02/2011",
    #     }
    # }
    #
    # document_data = {
    #     "type": "Contracheque",
    #     "form_data": {
    #             "Nome Completo": "FABRIZIO OLIVEIRA",
    #             "CNPJ": "608.834.132-72",
    #             "Razão Social": "globaltec",
    #             "Mês da Competência": "10",
    #             "Ano da Competência": "12",
    #    }
    # }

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

