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
IMAGE_PATH = "../dados_filtrados_v2_10.csv"  # assumes you're running from the project root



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
    with open("../dados_filtrados_v2_10.csv", "r", encoding="utf-8", errors="replace") as f:
        lines = [l.strip().split(';') for l in f.readlines()]

    
    lines = lines[1:]

    count = len(lines)
    count_partial = 0
    count_valids_total = 0
    count_invalids = 0
    count_valids_cpf = 0
    count_valids_rg = 0
    count_total_cpf = 0
    count_total_rg = 0

    for l in lines:
        doc_type = l[0]
        image_path = l[1]
        nome_aluno = l[2]
        cpf_aluno = l[3]
        data_nasc_aluno = l[4]
        certidao = l[5]
        nome_resp = l[6]
        data_nasc_resp = l[7]
        cpf_resp = l[8]
        rg_resp = l[9]

        with open(image_path, "rb") as f:
            image_bytes = f.read()

        # create a document data
        if (l[0] == 'CPF'):
            document_data = {
                "type": 'CPF',
                "form_data": {
                        "Nome Completo": nome_aluno,
                        "CPF": cpf_aluno,
                }
            }
            result = Validator.validate(image_bytes, document_data)
            result['status'] = 'done'    
            print("\n> Result of the analysis:\n", result)
            print("-------------------\n\n")

            if result['result'] == 'invalid':
                count_invalids += 1   
        
            elif result['result']:
                count_valids_cpf += 1  

            count_total_cpf += 1


        elif (l[0] == 'RG'):
            document_data = {
                "type": 'RG',
                "form_data": {
                        "Nome Completo": nome_resp,
                        "RG": rg_resp,
                        "Data de Nascimento": data_nasc_resp
                }
            }

            result = Validator.validate(image_bytes, document_data)
            result['status'] = 'done'    
            print("\n> Result of the analysis:\n", result)
            print("-------------------\n\n")
            if result['result'] == 'invalid':
                count_invalids += 1   
        
            elif result['result']:
                count_valids_rg += 1  
            
            count_total_rg += 1



        #if result['result']:
        #    count_valids += 1    
        '''
        if result['result'] == 'invalid':
            count_invalids += 1   
        
        elif result['result']:
            count_valids += 1  

        count_partial +=1
        
        partial_percent_valid = 100 * (count_valids / count_partial) 
        print(f"Percentual parcial validado: {partial_percent_valid:.2f}\n")
        '''


    count_valids_total = count_valids_rg + count_total_cpf

    percent_valid = 100 * (count_valids_total / count) 
    percent_valid_cpf = 100 * (count_valids_cpf/ count_total_cpf)
    percent_valid_rg = 100 * (count_valids_rg/ count_total_rg)

    print(f"Total de documentos de CPF processados: {count_total_cpf}\n")
    print(f"Total de documentos de RG processados: {count_total_rg}\n")
    print(f"Total de documentos validados: {count_valids_total}\n")
    print(f"Total de documentos não legíveis: {count_invalids}\n")
    print(f"Percentual validado CPF: {percent_valid_cpf:.2f}\n")
    print(f"Percentual validado RG: {percent_valid_rg:.2f}\n")
    print(f"Percentual validado total: {percent_valid:.2f}\n")


if __name__ == "__main__":
    main()

