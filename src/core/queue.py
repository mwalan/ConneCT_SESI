

from src.core.validator import Validator

from huey import RedisHuey
from huey.api import Result


class HueyValidationQueue:
    huey = RedisHuey("ValidatorQueue", url="redis://localhost")

    def __init__(self):
        self._register_tasks()

    def _register_tasks(self):
        @HueyValidationQueue.huey.task()
        def perform_validation(image_content, document_data):
            result = Validator.validate(image_content, document_data)
            result['status'] = 'done'
            return result

        self.perform_validation = perform_validation

    def add(self, image_content, document_data):
        return self.perform_validation.defer(image_content, document_data)

    def get_result(self, task_id: str) -> Result:
        task_result: Result = HueyValidationQueue.huey.storage.get(task_id)
        result = {'uuid': task_id}

        if task_result is None:
            result["status"] = "unknown task ID"
        elif not task_result.ready():
            result["status"] = "pending"
        elif task_result.failed:
            result["status"] = "failed"
        else:
            result = task_result.get()
            result['uuid'] = task_id

        return result


class DummyQueue:
    _jobs = {}

    @staticmethod
    def add(uuid, image, document_data):
        """Adiciona os dados na fila de trabalho"""
        ValidationQueue._jobs[uuid] = {
            "image": image,
            "document_data": document_data
        }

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
        if uuid not in ValidationQueue._jobs:
            return {"error": "uuid not found."}

        data = ValidationQueue._jobs[uuid]
        result = Validator.validate(data['image'], data['document_data'])

        result['status'] = 'done'
        result['uuid'] = uuid

        return result
