import os
import json
import io
import unicodedata
import re

import fitz  # PyMuPDF
from PIL import Image
from typing import List
import google.generativeai as genai


genai.configure(api_key="AIzaSyAQmcfT-WRo28KVGRQDu_YzmRBQkPBK8JE")

# ----------------------is_readable-----------------------------------------------


def is_readable(img):
    # Define a criatividade da IA para 0
    generation_config = {
        "temperature": 0
    }

    # Define o modelo Gemini-2.0-flash-lite
    model = genai.GenerativeModel(
        model_name='gemini-2.0-flash-lite', generation_config=generation_config)

    prompt = """
    1 - Analise a imagem anexada, que contém um documento.

    2 - Sua tarefa é determinar a legibilidade do texto presente na imagem.

    3 - Avalie os seguintes critérios:
        Foco: O texto está nítido ou borrado?
        Iluminação: A imagem está bem iluminada? Existem sombras que obscurecem partes do texto? Há reflexos (brilho) de flash?
        Contraste: O contraste entre o texto e o fundo é suficiente? O texto é legível ou se mistura com o fundo?
        Angulação: A imagem foi tirada de um ângulo que distorce o texto e o torna ilegível?
        Qualidade da imagem: A resolução é alta o suficiente para ler o texto? Existem artefatos de compressão ou ruído?
        Integridade do documento: O documento está completamente visível na imagem? Faltam bordas ou partes do texto?

    A sua resposta deve ser:
    legivel
    ou
    ilegivel

    """

    print("Enviando requisição para a API Gemini...")
    # print("entrada: ",model.count_tokens([prompt, img]))
    # print("texto: ", model.count_tokens(prompt))
    # print("imagem: ",model.count_tokens(img))
    response = model.generate_content([img, prompt])
    # print(response.text)
    # print("saida: ",model.count_tokens(response.text))

    if response.text.strip() == "legivel":
        return {
            "result": "valid",
            "details": {
                "status": "legivel"
            }
        }

    else:
        return {
            "result": "invalid",
            "details": {
                "status": "ilegivel"
            }
        }


# -------------------------CERTIDAO DE NASCIMENTO------------------------------------


def certidao_validator(fields, document_data, _fields_to_check, _nome_do_campo):

    result = fields_check(fields, document_data, _fields_to_check, _nome_do_campo, 'CertidaoDeNascimento')

    return result

# ---------------------DOCUMENTO GENERICO PARA CPF--------------------------------


def cpf_validator(fields, document_data, _fields_to_check, _nome_do_campo):

    result = fields_check(fields, document_data, _fields_to_check, _nome_do_campo, 'CPF')

    return result

# ---------------------DOCUMENTO GENERICO PARA RG--------------------------------


def rg_validator(fields, document_data, _fields_to_check, _nome_do_campo):

    result = fields_check(fields, document_data, _fields_to_check, _nome_do_campo, 'RG')

    return result

# ---------------------DOCUMENTO DE CARTEIRA DE TRABALHO--------------------------------


def CTPS_validator(fields, document_data, _fields_to_check, _nome_do_campo):

    result = fields_check(fields, document_data, _fields_to_check, _nome_do_campo, 'CTPS')

    return result

# ---------------------CARTEIRA DE VACINA--------------------------------

def vacina_validator(fields, document_data, _fields_to_check, _nome_do_campo):

    result = fields_check(fields, document_data, _fields_to_check, _nome_do_campo, 'CarteiraDeVacina')

    return result

# ---------------------DOCUMENTO PARA COMPROVANTE DE RESIDêNCIA--------------------------------

def comprovante_validator(fields, document_data, _fields_to_check, _nome_do_campo):


    result = fields_check(fields, document_data, _fields_to_check, _nome_do_campo, 'ComprovanteDeResidencia')

    return result

# ---------------------DOCUMENTO DE CONTRACHEQUE--------------------------------

def contracheque_validator(fields, document_data, _fields_to_check, _nome_do_campo):

    result = fields_check(fields, document_data, _fields_to_check, _nome_do_campo, 'Contracheque')

    return result


# ---------------------FUNÇÕES DE VALIDAÇÃO--------------------------------

def fields_check(result, document_data, _fields_to_check, _nome_do_campo, doc_type):
    print(doc_type)
    print("result gemini:")
    print(result)
    print("data forms:")
    print(document_data)

    # 1. Isolar e normalizar a seção 'dados' do primeiro dicionário
    dados_para_normalizar_gemini = result['details']['dados']
    dados_normalizados_gemini = normalize_recursively(
        dados_para_normalizar_gemini)

    # 2. Isolar e normalizar a seção 'form_data' do segundo dicionário
    dados_para_normalizar_form = document_data['form_data']
    dados_normalizados_form = normalize_recursively(dados_para_normalizar_form)

    # gemini conseguiu extrair os dados
    if result["result"] == "valid":

        # vamos verificar se os campos batem com o que
        # foi digitado no formulario
        valid = True
        status = ''

        fields = _fields_to_check[doc_type]  # "cnh": ["nome", "cpf"]
        for field in fields:
            nome_form = _nome_do_campo[field]["form"]
            nome_gemini = _nome_do_campo[field]["gemini"]

            print("testando campo:", field, ",nome form:",
                  nome_form, ",nome_gemini:", nome_gemini)

            # se o campo nao foi identificado pelo OCR, doc nao eh valido
            if nome_gemini not in result['details']['dados']:
                valid = False
                status = f'Campo {nome_form} não identificado pelo OCR.'
                break

                # se o campo foi identificado, mas nao bate com o digitado, tambem nao eh valido
            elif dados_normalizados_form[nome_form] != dados_normalizados_gemini[nome_gemini]:
                valid = False
                status = f'Campo {nome_form} do documento não bate com o formulário.'
                break

        print("resultado verificacao de consistencia:", valid, "status:", status)

        result["result"] = valid
        result["details"]['status'] = status

        return result


def normalize_text(text: str) -> str:
    """Remove acentos, converte para minúsculas e mantém apenas letras e números"""
    text = text.lower()
    text = unicodedata.normalize('NFD', text)
    text = ''.join(c for c in text if unicodedata.category(c)
                   != 'Mn')  # remove acentos
    # remove tudo que não for letra ou número
    text = re.sub(r'[^a-z0-9]', '', text)
    return text


def normalize_recursively(data):
    """
    Aplica recursivamente a função normalize_text a todos os valores de string
    em uma estrutura de dados (dicionário ou lista).
    """
    if isinstance(data, dict):
        # Se for um dicionário, cria um novo dicionário aplicando a função em cada valor.
        return {key: normalize_recursively(value) for key, value in data.items()}
    elif isinstance(data, list):
        # Se for uma lista, cria uma nova lista aplicando a função em cada elemento.
        return [normalize_recursively(element) for element in data]
    elif isinstance(data, str):
        # Se for uma string, aplica a normalização. Este é o nosso caso base.
        return normalize_text(data)
    else:
        # Para outros tipos de dados (int, float, bool, etc.), retorna o valor original.
        return data

# ---------------------EXTRATOR--------------------------------


def pdf2img(img_bytes):
    # Transforma o pdf em uma imagem concatenando as páginas.
    # Essa solucao eh um quebra galho porque as APIs dos sistemas
    # de IA generativa estao falhando com documentos PDFs que contem
    # imagens e textos. TODO: Investigar porque essa solucao nao eh
    # escalavel para documentos longos.
    pdf = fitz.open(stream=io.BytesIO(img_bytes))
    page_images = []

    for page in pdf:
        # Render page to an image at 300 DPI
        pix = page.get_pixmap(dpi=300)
        # Convert to a PIL image
        page_img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        page_images.append(page_img)

    if not page_images:
        raise Exception("PDF file has no pages or content to process.")

    # Combine all page images into a single vertical image
    total_height = sum(img.height for img in page_images)
    max_width = max(img.width for img in page_images)

    img = Image.new("RGB", (max_width, total_height))

    y_offset = 0
    for page_img in page_images:
        img.paste(page_img, (0, y_offset))
        y_offset += page_img.height

    return img


def extract_fields(img, mime_type: str, fields: List[str], contraints: List[str]):
    #set da criatividade da IA para 0
    generation_config = {
        "temperature": 0
    }

    if 'pdf' in mime_type:
        # img = genai.upload_file(img, mime_type=mime_type)
        img = pdf2img(img_bytes)  # TODO: mover para um lugar melhor e encontrar uma solucao melhor para pdfs.
    else:
        img = Image.open(img)

    model = genai.GenerativeModel(model_name='gemini-2.0-flash-lite', generation_config = generation_config)

    prompt = f"""
        Extraia os seguintes campos da imagem e os retorne como um json.
        Uso o nome do campo como a chave no json, seguindo o formato passado na lista.
        Se uma informação não estiver claramente visível, não existir ou estiver ilegível, use "N/A" para o valor correspondente.
        Fields: {fields}
        Se o doc não obedecer a lista de restrições abaixo, responda 'Documento Invalido'.
        {contraints}
    """

    response = model.generate_content([img, prompt])

    if response.text.strip() == "Documento Invalido":
        return {"result": "invalid", "details": "Documento não legível ou inválido."}
    else:

        try:
            # A resposta pode vir com ```json ... ``` ou apenas o JSON direto.
            # Vamos tentar limpar isso.
            # print("saida: ",model.count_tokens(response.text))
            raw_text = response.text

            # Tentativa de extrair o JSON do texto
            json_start_index = raw_text.find('{')
            json_end_index = raw_text.rfind('}') + 1

            if json_start_index != -1 and json_end_index != -1 and json_start_index < json_end_index:
                json_str = raw_text[json_start_index:json_end_index]
                try:
                    dados_extraidos = json.loads(json_str)
                    print("Dados extraídos com sucesso (JSON):", dados_extraidos)
                    result = {
                        "result": "valid",
                        "details": {
                            "status": "json extraido com sucesso",
                            "dados": dados_extraidos
                        }
                    }
                    return result

                except json.JSONDecodeError:
                    result = {
                        "result": "invalid",
                        "details": {
                            "status": "Erro ao decodificar o JSON.",
                            "dados": raw_text
                        }
                    }
                    return result
            else:
                result = {
                    "result": "invalid",
                    "details": {
                        "status": "Resultado não é um JSON.",
                        "dados": raw_text
                    }
                }
                return result

        except Exception as e:

            print(f"Erro ao chamar a API Gemini: {e}")
            if hasattr(e, 'response') and hasattr(e.response, 'prompt_feedback'):
                print(f"Prompt Feedback: {e.response.prompt_feedback}")

            result = {
                "result": "invalid",
                "details": {
                    "status": "Erro ao chamar a API do Gemini.",
                    "dados": str(e)
                }
            }

            return result
