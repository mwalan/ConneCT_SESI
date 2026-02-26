import re
import unicodedata

from .image_data_extraction import image_data_extractor

# -------------------------CERTIDAO DE NASCIMENTO------------------------------------


def certidao_validator(fields, document_data, _fields_to_check, _nome_do_campo):
    result = fields_check(
        fields, document_data, _fields_to_check, _nome_do_campo, "CertidaoDeNascimento"
    )
    return result


# ---------------------DOCUMENTO GENERICO PARA CPF--------------------------------


def cpf_validator(fields, document_data, _fields_to_check, _nome_do_campo):
    result = fields_check(
        fields, document_data, _fields_to_check, _nome_do_campo, "CPF"
    )
    return result


# ---------------------DOCUMENTO GENERICO PARA RG--------------------------------
def rg_validator(fields, document_data, _fields_to_check, _nome_do_campo):
    result = fields_check(fields, document_data, _fields_to_check, _nome_do_campo, "RG")
    return result


# ---------------------DOCUMENTO DE CARTEIRA DE TRABALHO--------------------------------


def CTPS_validator(fields, document_data, _fields_to_check, _nome_do_campo):

    result = fields_check(
        fields, document_data, _fields_to_check, _nome_do_campo, "CTPS"
    )

    return result


# ---------------------CARTEIRA DE VACINA--------------------------------


def vacina_validator(fields, document_data, _fields_to_check, _nome_do_campo):

    result = fields_check(
        fields, document_data, _fields_to_check, _nome_do_campo, "CarteiraDeVacina"
    )

    return result


# ---------------------DOCUMENTO PARA COMPROVANTE DE RESIDêNCIA--------------------------------


def comprovante_validator(fields, document_data, _fields_to_check, _nome_do_campo):

    result = fields_check(
        fields,
        document_data,
        _fields_to_check,
        _nome_do_campo,
        "ComprovanteDeResidencia",
    )

    return result


# ---------------------DOCUMENTO DE CONTRACHEQUE--------------------------------


def contracheque_validator(fields, document_data, _fields_to_check, _nome_do_campo):

    result = fields_check(
        fields, document_data, _fields_to_check, _nome_do_campo, "Contracheque"
    )

    return result


# ---------------------FUNÇÕES DE VALIDAÇÃO--------------------------------


def fields_check(result, document_data, _fields_to_check, _nome_do_campo, doc_type):
    print(doc_type)
    print("result gemini:")
    print(result)
    print("data forms:")
    print(document_data)

    # 1. Isolar e normalizar a seção 'dados' do primeiro dicionário
    dados_para_normalizar_gemini = result["details"]["dados"]
    dados_normalizados_gemini = normalize_recursively(dados_para_normalizar_gemini)

    # 2. Isolar e normalizar a seção 'form_data' do segundo dicionário
    dados_para_normalizar_form = document_data["form_data"]
    dados_normalizados_form = normalize_recursively(dados_para_normalizar_form)

    # gemini conseguiu extrair os dados
    if result["result"] == "valid":

        # vamos verificar se os campos batem com o que
        # foi digitado no formulario
        valid = True
        status = ""

        fields = _fields_to_check[doc_type]  # "cnh": ["nome", "cpf"]
        for field in fields:
            nome_form = _nome_do_campo[field]["form"]
            nome_gemini = _nome_do_campo[field]["gemini"]

            print(
                "testando campo:",
                field,
                ",nome form:",
                nome_form,
                ",nome_gemini:",
                nome_gemini,
            )

            # se o campo nao foi identificado pelo OCR, doc nao eh valido
            if nome_gemini not in result["details"]["dados"]:
                valid = False
                status = f"Campo {nome_form} não identificado pelo OCR."
                break

                # se o campo foi identificado, mas nao bate com o digitado, tambem nao eh valido
            elif (
                dados_normalizados_form[nome_form]
                != dados_normalizados_gemini[nome_gemini]
            ):
                valid = False
                status = f"Campo {nome_form} do documento não bate com o formulário."
                break

        print("resultado verificacao de consistencia:", valid, "status:", status)

        result["result"] = valid
        result["details"]["status"] = status

        return result


def normalize_text(text: str) -> str:
    """Remove acentos, converte para minúsculas e mantém apenas letras e números"""
    text = text.lower()
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")  # remove acentos
    # remove tudo que não for letra ou número
    text = re.sub(r"[^a-z0-9]", "", text)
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


_validators = {
    "RG": rg_validator,
    "CPF": cpf_validator,
    "CertidaoDeNascimento": certidao_validator,
    "CTPS": CTPS_validator,
    "ComprovanteDeResidencia": comprovante_validator,
    "CarteiraDeVacina": vacina_validator,
    "Contracheque": contracheque_validator,
}


_fields_to_check = {
    "RG": ["nome", "RG", "data_emissao", "orgao_emissor", "UF"],
    "CPF": ["nome", "CPF"],
    "CertidaoDeNascimento": [
        "nome",
        "nome_pai",
        "nome_mae",
        "data_nascimento",
        "numero_certidao",
        "municipio",
        "UF",
    ],
    "CTPS": ["nome", "data_nascimento", "CPF"],
    "ComprovanteDeResidencia": [
        "nome",
        "logradouro_endereço",
        "numero_endereço",
        "cep_endereço",
        "bairro_endereço",
        "cidade_endereço",
        "data_emissao",
    ],
    "CarteiraDeVacina": ["nome", "data_nascimento"],
    "Contracheque": [
        "nome",
        "CNPJ",
        "razao_social",
        "mes_competencia",
        "ano_competencia",
    ],
}

_constraints_to_follow = {
    "RG": ["Deve ser legível", "Deve possuir foto", "Deve possuir uma digital de dedo"],
    "CPF": ["Deve ser legível"],
    "CertidaoDeNascimento": ["Deve ser legível"],
    "CTPS": [
        "Deve ser legível",
        "Deve possuir foto",
        "Deve possuir uma digital de dedo",
    ],
    "ComprovanteDeResidencia": ["Deve ser legível"],
    "CarteiraDeVacina": ["Deve ser legível"],
    "Contracheque": ["Deve ser legível"],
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
    "RG": {"form": "RG", "gemini": "RG"},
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
    "data_nascimento": {
        "form": "Data de Nascimento",
        "gemini": "data_nascimento",
    },
    "numero_certidao": {
        "form": "Número da Certidâo de Nascimento",
        "gemini": "numero_certidao",
    },
    "data_emissao": {
        "form": "Data de Emissâo",
        "gemini": "data_emissao",
    },
    "logradouro_endereço": {
        "form": "Logradouro do Endereço",
        "gemini": "logradouro_endereço",
    },
    "numero_endereço": {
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
    "cep_endereço": {
        "form": "CEP do Endereço",
        "gemini": "cep_endereço",
    },
}


class Validator:
    """Class to abstract the function being used for document validation"""

    @staticmethod
    def validate(llm, file, mime_type, document_data):
        """Realiza a validacao de um documento"""

        doc_type = document_data["type"]

        if doc_type not in _validators:
            return {
                "error": f"validator for document type '{doc_type}' not implemented."
            }

        fields = image_data_extractor(
            llm,
            file,
            mime_type,
            _fields_to_check[doc_type],
            _constraints_to_follow[doc_type],
        )

        fn = _validators[doc_type]  # cnh_validator

        result = fn(fields, document_data, _fields_to_check, _nome_do_campo)

        print(result)

        return result
