import os
import sys
import json
import time
import requests
import unicodedata
import re
import io
from PIL import Image
from src.core.validator import Validator 
import fitz  # PyMuPDF

image_path = 'data/docs-web/comprovante_res/comprovante_residencia.jpg'

def main():
    with open(image_path, "rb") as f:
            img_bytes = f.read()

    extensao = image_path.split('.')[-1].lower()
    if extensao in ['jpg', 'jpeg', 'png', 'gif', 'bmp']:
        print(f"Detectado arquivo de imagem: {image_path}")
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

        # create a document data
    document_data = {
        "type": "ComprovanteDeResidencia",
        "form_data": {
                "Nome Completo": "FLAVIA CRISTINA PEREIRA BEZERRA",
                "Rua do Endereço": "R GREGORIO DE SOUZA",
                "Número do Endereço": "356",
                "CEP do Endereço": "03531020"
       }
    }

        # send a request
        # request_uuid = send_new_analysis(img_path, img_ext, image_bytes, document_data)
    result = Validator.validate(img, document_data)
    result['status'] = 'done'    
    print("\n> Result of the analysis:\n", result)
    print("-------------------\n\n")

if __name__ == "__main__":
    main()