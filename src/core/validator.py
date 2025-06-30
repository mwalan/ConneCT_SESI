
from src.core.validators.gemini import gemini_cnh_validator
from src.core.validators.gemini import gemini_rg_validator
from src.core.validators.gemini import gemini_cpf_validator
from src.core.validators.gemini import gemini_certidao_validator
from src.core.validators.gemini import gemini_id_validator
from src.core.validators.gemini import is_readable

_validators = {
    "cnh": gemini_cnh_validator,
    "rg" : gemini_rg_validator,
    "cpf": gemini_cpf_validator,
    "certidao de nascimento": gemini_certidao_validator,
    "identidade": gemini_id_validator,
}

_fields_to_check = {
    "cnh": ["nome", "cpf","rg","data_nascimento"],
    "rg":["nome","rg","data_nascimento"],
    "cpf": ["nome", "cpf", "data_nascimento" ],
    "certidao de nascimento": ["nome","data_nascimento","numero_certidao","data_emissao"],
    "identidade":["nome", "cpf", "data_nascimento"],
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
        result = fn(image, document_data)

        print("result gemini:")
        print(result)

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

                print("testando campo:", field, "nome form:", nome_form, "nome_gemini:", nome_gemini)
                
                # se o campo nao foi identificado pelo OCR, doc nao eh valido
                if nome_gemini not in  result['details']['dados']:
                    valid = False 
                    status = f'Campo {nome_form} não identificado pelo OCR.'
                    break
                    
                # se o campo foi identificado, mas nao bate com o digitado, tambem nao eh valido
                elif document_data['form_data'][nome_form] != result['details']['dados'][nome_gemini]:
                    valid = False 
                    status = f'Campo {nome_form} do documento não bate com o formulário.'
                    break

            print("resultado verificacao de consistencia:", valid, "status:", status)
            
            result["result"] = valid
            result["details"]['status'] = status

        return result

