
from src.core.validators.gemini import rg_validator
from src.core.validators.gemini import cpf_validator
from src.core.validators.gemini import certidao_validator
from src.core.validators.gemini import CTPS_validator
from src.core.validators.gemini import vacina_validator
from src.core.validators.gemini import comprovante_validator
from src.core.validators.gemini import contracheque_validator
from src.core.validators.gemini import is_readable
from src.core.validators.gemini import extract_fields
from src.core.validators.opensource import validator_opensource

import unicodedata
import re

USE_GEMINI = True

if USE_GEMINI:
    _validators = {
        "RG" : rg_validator,
        "CPF": cpf_validator,
        "CertidaoDeNascimento": certidao_validator,
        "CTPS" : CTPS_validator,
        "ComprovanteDeResidencia" : comprovante_validator,
        "CarteiraDeVacina" : vacina_validator,
        "Contracheque" : contracheque_validator,
    }
else:
    _validators = {
        "RG" : validator_opensource,
        "CPF": validator_opensource,
        "CertidaoDeNascimento": validator_opensource,
        "CTPS" : validator_opensource,
        "ComprovanteDeResidencia" : validator_opensource,
        "CarteiraDeVacina" : validator_opensource,
        "Contracheque" : validator_opensource,
    }


_fields_to_check = {
    "RG":["nome","RG","data_emissao","orgao_emissor","UF"],
    "CPF": ["nome","CPF" ],
    "CertidaoDeNascimento": ["nome","nome_pai","nome_mae","data_nascimento","numero_certidao","municipio","UF"],
    "CTPS": ["nome","data_nascimento","CPF"],
    "ComprovanteDeResidencia": ["nome","logradouro_endereço","numero_endereço","cep_endereço", "bairro_endereço", "cidade_endereço","data_emissao"],
    "CarteiraDeVacina" : ["nome","data_nascimento"],
    "Contracheque": ["nome","CNPJ","razao_social","mes_competencia","ano_competencia"]
}

_constraints_to_follow = {
    "RG":["Deve ser legível", "Deve possuir foto", "Deve possuir uma digital de dedo"],
    "CPF": ["Deve ser legível"],
    "CertidaoDeNascimento": ["Deve ser legível"],
    "CTPS": ["Deve ser legível", "Deve possuir foto", "Deve possuir uma digital de dedo"],
    "ComprovanteDeResidencia": ["Deve ser legível"],
    "CarteiraDeVacina" : ["Deve ser legível"],
    "Contracheque": ["Deve ser legível"]
}

_nome_do_campo = {
    "nome": {
        "form": "Nome Completo", 
        "gemini": "nome",
    },
    "CPF": {
        "form": "CPF",
        "gemini": "CPF",
    },
    "orgao_emissor": {
        "form": "Orgâo Emissor", 
        "gemini": "orgao_emissor",
    },
    "UF": {
        "form": "UF", 
        "gemini": "UF",
    },
    "RG": {
        "form": "RG",
        "gemini": "RG"
    },
    "CNPJ": {
        "form": "CNPJ", 
        "gemini": "CNPJ",
    },
    "razao_social": {
        "form": "Razão Social", 
        "gemini": "razao_social",
    },
    "mes_competencia": {
        "form": "Mês da Competência", 
        "gemini": "mes_competencia",
    },
    "ano_competencia": {
        "form": "Ano da Competência", 
        "gemini": "ano_competencia",
    },
    "nome_pai": {
        "form": "Nome do Pai", 
        "gemini": "nome_pai",
    },
    "nome_mae": {
        "form": "Nome da Mãe", 
        "gemini": "nome_mae",
    },
    "municipio": {
        "form": "Município", 
        "gemini": "municipio",
    },
    "data_nascimento" :{
        "form": "Data de Nascimento",
        "gemini": "data_nascimento",
    },
    "numero_certidao" : {
        "form": "Número da Certidâo de Nascimento",
        "gemini": "numero_certidao",
    },
    "data_emissao":{
        "form": "Data de Emissâo",
        "gemini": "data_emissao",
    },
    "logradouro_endereço":{
        "form": "Logradouro do Endereço",
        "gemini": "logradouro_endereço",
    },
    "numero_endereço":{
        "form": "Número do Endereço",
        "gemini": "numero_endereço",
    },
    "bairro_endereço": {
        "form": "Bairro do Endereço", 
        "gemini": "bairro_endereço",
    },
    "cidade_endereço": {
        "form": "Cidade do Endereço", 
        "gemini": "cidade_endereço",
    },
    "cep_endereço":{
        "form": "CEP do Endereço",
        "gemini": "cep_endereço",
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
        
        fields = extract_fields(image, _fields_to_check[doc_type],_constraints_to_follow[doc_type])

        fn = _validators[doc_type]  # cnh_validator

        result = fn(fields, document_data, _fields_to_check, _nome_do_campo)   

        print(result)

        return result
        
        

