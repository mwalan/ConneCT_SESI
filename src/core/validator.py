
from src.core.validators.gemini import gemini_generic_rg_validator
from src.core.validators.gemini import gemini_generic_cpf_validator
from src.core.validators.gemini import gemini_certidao_validator
from src.core.validators.gemini import is_readable
from src.core.validators.opensource import validator_opensource

import unicodedata
import re

USE_GEMINI = True

if USE_GEMINI:
    _validators = {
        "rg" : gemini_generic_rg_validator,
        "cpf": gemini_generic_cpf_validator,
        "certidao de nascimento": gemini_certidao_validator,
    }
else:
    _validators = {
        "rg" : validator_opensource,
        "cpf": validator_opensource,
        "certidao de nascimento": validator_opensource,
    }



_fields_to_check = {
    "cnh": ["nome", "cpf","rg","data_nascimento"],
    "rg":["nome","rg","data_nascimento"],
    "cpf": ["nome", "cpf" ],
    "certidao de nascimento": ["nome","data_nascimento","numero_certidao","data_emissao"],
}

_nome_do_campo = {
    "nome": {
        "form": "Nome Completo", 
        "gemini": "NOME_COMPLETO",
    },
    "cpf": {
        "form": "CPF",
        "gemini": "CPF",
    },
    "rg": {
        "form": "RG",
        "gemini": "REGISTRO_GERAL"
    },
    "data_nascimento" :{
        "form": "Data de Nascimento",
        "gemini": "DATA_NASCIMENTO",
    },
    "numero_certidao" : {
        "form": "Numero da Certidao de Nascimento",
        "gemini": "MATRICULA",
    },
    "data_emissao":{
        "form": "Data de Emissao",
        "gemini": "DATA_EMISSAO",
    },
}

def normalize_text(text: str) -> str:
    """Remove acentos, converte para minúsculas e mantém apenas letras e números"""
    text = text.lower()
    text = unicodedata.normalize('NFD', text)
    text = ''.join(c for c in text if unicodedata.category(c) != 'Mn')  # remove acentos
    text = re.sub(r'[^a-z0-9 ]', ' ', text)  # mantém letras, números e espaços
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


class Validator:
    """Class to abstract the function being used for document validation"""

    @staticmethod
    def validate(image, document_data):
        """Realiza a validacao de um documento"""

        doc_type = document_data['type']

        if doc_type not in _validators:
            return {"error": f"validator for document type '{doc_type}' not implemented."}
        
        readability = is_readable(image)
        print(readability)

        if readability["result"] == "invalid":
            return readability
        

        fn = _validators[doc_type]  # gemini_cnh_validator
        # TODO: passar também o fields to check como argumento. A chamada deve ficar como indicado abaixo
        #result = fn(image, document_data, _fields_to_check, _nome_do_campo)  
        result = fn(image, document_data)  



        
        #########################
        # TODO: MOVER CÓDIGO ABAIXO PARA UMA FUNÇÃO E CHAMAR A FUNÇÃO NOS VALIDATORS DO GEMINI
        #########################
        print("result gemini:")
        print(result)
        print("data forms:")
        print(document_data)

        # 1. Isolar e normalizar a seção 'dados' do primeiro dicionário
        dados_para_normalizar_gemini = result['details']['dados']
        dados_normalizados_gemini = normalize_recursively(dados_para_normalizar_gemini)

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

                print("testando campo:", field, ",nome form:", nome_form, ",nome_gemini:", nome_gemini)
                
                # se o campo nao foi identificado pelo OCR, doc nao eh valido
                if nome_gemini not in  result['details']['dados']:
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
        
        #########################
        # FIM DO CÓDIGO A SER MOVIDO 
        #########################

        return result
