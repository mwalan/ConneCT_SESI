
from src.core.validators.gemini import gemini_generic_rg_validator
from src.core.validators.gemini import gemini_generic_cpf_validator
from src.core.validators.gemini import gemini_certidao_validator
from src.core.validators.gemini import gemini_CTPS_validator
from src.core.validators.gemini import gemini_vacina_validator
from src.core.validators.gemini import gemini_comprovante_validator
from src.core.validators.gemini import gemini_contracheque_validator
from src.core.validators.gemini import is_readable
from src.core.validators.opensource import validator_opensource

import unicodedata
import re

USE_GEMINI = True

if USE_GEMINI:
    _validators = {
        "RG" : gemini_generic_rg_validator,
        "CPF": gemini_generic_cpf_validator,
        "certidao de nascimento": gemini_certidao_validator,
        "CTPS" : gemini_CTPS_validator,
        "Comprovante de Residencia" : gemini_comprovante_validator,
        "Carteira de Vacina" : gemini_vacina_validator,
        "Contracheque" : gemini_contracheque_validator,
    }
else:
    _validators = {
        "RG" : validator_opensource,
        "CPF": validator_opensource,
        "certidao de nascimento": validator_opensource,
        "CTPS" : validator_opensource,
        "Comprovante de Residencia" : validator_opensource,
        "Carteira de Vacina" : validator_opensource,
        "Contracheque" : validator_opensource,
    }


_fields_to_check = {
    "RG":["nome","RG","data_nascimento"],
    "CPF": ["nome","data_nascimento","CPF" ],
    "certidao de nascimento": ["nome","data_nascimento","numero_certidao"],
    "CTPS": ["nome","data_nascimento","CPF"],
    "Comprovante de Residencia": ["nome","rua_endereço","numero_endereço","cep_endereço"],
    "Carteira de Vacina" : ["nome","data_nascimento"],
    "Contracheque": ["nome","CPF"]
}

_nome_do_campo = {
    "nome": {
        "form": "Nome Completo", 
        "gemini": "NOME_COMPLETO",
    },
    "CPF": {
        "form": "CPF",
        "gemini": "CPF",
    },
    "RG": {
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
    "rua_endereço":{
        "form": "Rua do Endereço",
        "gemini": "RUA_ENDEREÇO",
    },
    "numero_endereço":{
        "form": "Número do Endereço",
        "gemini": "NUMERO_ENDEREÇO",
    },
    "cep_endereço":{
        "form": "CEP do Endereço",
        "gemini": "CEP_ENDEREÇO",
    },
}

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
        result = fn(image, document_data, _fields_to_check, _nome_do_campo)  

        return result
