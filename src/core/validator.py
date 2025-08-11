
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
        "RG" : gemini_generic_rg_validator,
        "CPF": gemini_generic_cpf_validator,
        "certidao de nascimento": gemini_certidao_validator,
    }
else:
    _validators = {
        "RG" : validator_opensource,
        "CPF": validator_opensource,
        "certidao de nascimento": validator_opensource,
    }



_fields_to_check = {
    "RG":["nome","RG","data_nascimento"],
    "CPF": ["nome", "CPF" ],
    "certidao de nascimento": ["nome","data_nascimento","numero_certidao","data_emissao"],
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
