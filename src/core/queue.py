import io
import os

import fitz  # PyMuPDF
from huey import RedisHuey
from huey.api import Result
from PIL import Image

# import pymupdf
from src.core.llm.factory import LLMFactory
from src.core.llm.types import LLMProvider
from src.core.validator import Validator

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")

huey_conn = RedisHuey("ValidatorQueue", url=f"redis://{REDIS_HOST}:6379/0")


@huey_conn.task()
def huey_add_validation_task(config, file, mime_type, document_data):
    llm: LLMProvider = LLMFactory.build(config["llm"], config)
    result = Validator.validate(llm, file, mime_type, document_data)
    result["status"] = "done"
    return result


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
