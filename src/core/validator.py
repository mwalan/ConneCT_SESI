
from src.core.validators.gemini import gemini_cnh_validator


_validators = {
    "cnh": gemini_cnh_validator,
}

class Validator:
    """Class to abstract the function being used for document validation"""

    @staticmethod
    def validate(image, document_data):
        """Realiza a validacao de um documento"""
        doc_type = document_data['type']

        if doc_type not in _validators:
            return {"error": f"validator for document type '{doc_type}' not implemented."}

        fn = _validators[doc_type]  # gemini_cnh_validator
        result = fn(image, document_data)

        return result
