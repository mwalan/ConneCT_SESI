

from src.core.validator import Validator


class ValidationQueue:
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
