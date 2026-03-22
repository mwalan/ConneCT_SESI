import io
import os
import json

import fitz  # PyMuPDF
from huey import RedisHuey
from huey.api import Result
from PIL import Image

# import pymupdf
from src.core.llm.factory import LLMFactory
from src.core.llm.types import LLMProvider
from src.core.validator import Validator
from src.core.discountsV3 import get_org_info, calcular_beneficio


REDIS_HOST = os.getenv("REDIS_HOST", "localhost")

huey_conn = RedisHuey("ValidatorQueue", url=f"redis://{REDIS_HOST}:6379/0")


@huey_conn.task()
def huey_add_validation_task(config, file, mime_type, document_data):
    llm: LLMProvider = LLMFactory.build(config["llm"], config)
    result = Validator.validate(llm, file, mime_type, document_data)
    result["status"] = "done"
    return result

@huey_conn.task()
def task_calculate_discount(config, file_bytes, mime_type):
    """Tarefa que extrai dados e calcula o desconto"""
    llm = LLMFactory.build(config["llm"], config)
    
    # 1. Extração via IA
    extraido = get_org_info(llm, file_bytes, mime_type)
    
    if not extraido or extraido.get("result") != "valid":
        error_msg = {"status": "error", "message": "Falha na extração de dados"}
        print(f"--- ERRO NO WORKER ---\n{json.dumps(error_msg, indent=4)}")
        return error_msg

    info_extraida = extraido.get("details", {}).get("dados", {})
    cnpj = info_extraida.get("cpnj")
    nome = info_extraida.get("empresa para que trabalha", "Não identificado")

    # 2. Cálculo do Desconto
    desconto, motivo = calcular_beneficio(cnpj, nome)

    # 3. Monta o dicionário de resposta
    resultado_final = {
        "status": "done",
        "empresa": nome,
        "cnpj": cnpj,
        "desconto": desconto,
        "motivo": motivo
    }

    print("\n" + "="*40)
    print("RESULTADO DO CÁLCULO DE DESCONTO:")
    print(json.dumps(resultado_final, indent=4, ensure_ascii=False))
    print("="*40 + "\n")

    return resultado_final


def huey_get_result(task_id: str) -> Result:
    result: Result = huey_conn.result(task_id)

    if result is None:
        return {"uuid": task_id, "status": "not ready"}
    else:
        result["uuid"] = task_id
        return result


class DummyQueue:
    _jobs = {}

    @staticmethod
    def add(uuid, image, document_data):
        """Adiciona os dados na fila de trabalho"""
        DummyQueue._jobs[uuid] = {"image": image, "document_data": document_data}

    @staticmethod
    def get():
        """Obtem trabalho, se existir algum"""
        return None

    @staticmethod
    def close(uuid, result):
        """Finaliza uma tarefa com um determinado resultado"""

    @staticmethod
    def get_result(uuid):
        """Retorna o status de uma tarefa ou um status de nao concluido."""
        if uuid not in DummyQueue._jobs:
            return {"error": "uuid not found."}

        data = DummyQueue._jobs[uuid]
        result = Validator.validate(data["image"], data["document_data"])

        result["status"] = "done"
        result["uuid"] = uuid

        return result
