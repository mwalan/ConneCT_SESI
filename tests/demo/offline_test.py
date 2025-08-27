import os
import sys
import json
import time
import requests
import unicodedata
import re
import io
from PIL import Image
import fitz  # PyMuPDF

from src.core.validator import Validator 

URL = "http://127.0.0.1:8000"
VALIDATION_ENDPOINT = URL + "/validate/"
RESULT_ENDPOINT = URL + "/result/"
# IMAGE_PATH = "data/docs-web/cnh2.jpg"  # assumes you're running from the project root
IMAGE_PATH = "dados_filtrados.csv"  # assumes you're running from the project root



def main():
    with open("dados_filtrados.csv", "r", encoding="utf-8", errors="replace") as f:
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

        extensao = image_path.split('.')[-1].lower()
        if extensao in ['jpg', 'jpeg', 'png', 'gif', 'bmp']:
            print(f"Detectado arquivo de imagem: {image_path}")
            img = Image.open(io.BytesIO(image_bytes))

        # try:
        # async with aiofiles.open(file_path, "wb") as out_file:
        #     image_content = await image.read()
        #     await out_file.write(image_content)
        # except Exception as e:
        #    print(f"Ocorreu um erro ao processar a imagem: {e}")

        elif extensao == 'pdf':
        # print(f"Detectado arquivo PDF: {file_path}")
            pdf = fitz.open(stream=io.BytesIO(image_bytes))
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

        # create a document data
        if (l[0] == 'CPF'):
            document_data = {
                "type": 'CPF',
                "form_data": {
                        "Nome Completo": nome_aluno,
                        "CPF": cpf_aluno,
                        "Data de Nascimento": data_nasc_aluno,
                }
            }
            result = Validator.validate(img, document_data)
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

