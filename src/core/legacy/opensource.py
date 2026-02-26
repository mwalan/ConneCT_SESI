from doctr.io import DocumentFile
from doctr.models import ocr_predictor
from typing import Dict, List
import Levenshtein
import unicodedata
import re


def busca_segunda_chance(texto_normalizado: str, termo_normalizado: str, limiar: float = 0.85) -> bool:
    tamanho_termo = len(termo_normalizado)
    erros_maximos = int((1 - limiar) * tamanho_termo)
    alcance = range(-erros_maximos, erros_maximos + 1)

    for delta in alcance:
        tamanho_janela = tamanho_termo + delta
        if tamanho_janela < 1 or tamanho_janela > len(texto_normalizado):
            continue
        
        for i in range(len(texto_normalizado) - tamanho_janela + 1):
            janela = texto_normalizado[i:i + tamanho_janela]
            similaridade = Levenshtein.ratio(termo_normalizado, janela)
            if similaridade >= limiar:
                return True  
             
    return False

def normalize_text(text: str) -> str:
    text = text.lower()
    text = unicodedata.normalize('NFD', text)
    text = ''.join(c for c in text if unicodedata.category(c) != 'Mn') 
    text = re.sub(r'[^a-z0-9]', '', text)  
    return text

def check_pdf(image):
    return image.startswith(b'%PDF')

def validator_opensource(image, document_data, _fields_to_check, _nome_do_campo):
    model = ocr_predictor(
        det_arch='db_resnet50',
        reco_arch='sar_resnet31',
        pretrained=True
    )

    if(check_pdf(image)):
        document = DocumentFile.from_pdf(image)
    else:
        document = DocumentFile.from_images(image)
    
    text = model(document)

    extracted_text = []
    for page in text.pages:
        for block in page.blocks:
            for line in block.lines:
                for word in line.words:
                    extracted_text.append(word.value)
    
    concatenated_text = ''.join(extracted_text)
    normalized_text = normalize_text(concatenated_text)
    
    print(normalized_text)

    doc_type = document_data['type']
    fields = _fields_to_check[doc_type]
    dados_documento = document_data['form_data']
    campos_para_buscar = {normalize_text(dados_documento[_nome_do_campo[field]["form"]]): False for field in fields}

    for chave_normalizada in campos_para_buscar:
        if chave_normalizada in normalized_text:
            campos_para_buscar[chave_normalizada] = True
    
    
    for chave_normalizada, encontrado in campos_para_buscar.items():
        if not encontrado:
            if busca_segunda_chance(normalized_text, chave_normalizada):
                campos_para_buscar[chave_normalizada] = True
                
    
    valido = all(campos_para_buscar.values())

    return {
                "result": valido,
                "details": campos_para_buscar
            }

