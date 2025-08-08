import os
import sys
import json
import time
import requests
import unicodedata
import re

from src.core.validator import Validator 

URL = "http://127.0.0.1:8000"
VALIDATION_ENDPOINT = URL + "/validate/"
RESULT_ENDPOINT = URL + "/result/"
# IMAGE_PATH = "data/docs-web/cnh2.jpg"  # assumes you're running from the project root
IMAGE_PATH = "../rematricula/371cd95b-d6b9-455c-8ed7-da14f6eaf877_17246761935326549358830563441376.jpg"  # assumes you're running from the project root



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


def main():
    with open("dados_filtrados.csv", "r") as f:
        lines = [l.strip().split(';') for l in f.readlines()]
    
    lines = lines[1:]

    count = len(lines)
    count_partial = 0
    count_valids = 0
    count_invalids = 0

    for l in lines:
        image_path = l[1]
        nome = l[2]
        cpf = l[3]

        with open(image_path, "rb") as f:
            image_bytes = f.read()

        # create a document data
        document_data = {
            "type": "cpf",
            "form_data": {
                    "Nome Completo": nome,
                    "CPF": cpf,
            }
        }

        # send a request
        # request_uuid = send_new_analysis(img_path, img_ext, image_bytes, document_data)
        result = Validator.validate(image_bytes, document_data)
        result['status'] = 'done'    
        print("\n> Result of the analysis:\n", result)
        print("-------------------\n\n")

        #if result['result']:
        #    count_valids += 1    

        if result['result'] == 'invalid':
            count_invalids += 1   
        
        elif result['result']:
            count_valids += 1  

        count_partial +=1
        
        partial_percent_valid = 100 * (count_valids / count_partial) 
        print(f"Percentual parcial validado: {partial_percent_valid:.2f}\n")


    percent_valid = 100 * (count_valids / count) 
    print(f"Total de documentos processados: {count}\n")
    print(f"Total de documentos validados: {count_valids}\n")
    print(f"Total de documentos não legíveis: {count_invalids}\n")
    print(f"Percentual validado: {percent_valid:.2f}\n")


if __name__ == "__main__":
    main()

