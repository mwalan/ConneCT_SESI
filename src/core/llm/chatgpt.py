import base64
import io
from typing import List

from openai import OpenAI
from PIL import Image

from src.core.files import FileData

from .types import LLMProvider, LLMResponse


class Chatgpt(LLMProvider):

    def __init__(self, config):
        self.client = OpenAI(api_key=config["api_key"])
        self._model = config["model"]

    def generate(
        self,
        query: str,
        imgs: List[FileData] | None = None,
        files: List[FileData] | None = None,
    ) -> LLMResponse:
        imgs = imgs or []
        files = files or []

        prompt = {"role": "user", "content": []}

        for f in files:
            prompt["content"].append(
                {
                    "type": "input_file",
                    "file_data": f.base64_url(),
                    "filename": str(f.path),
                }
            )

        for i in imgs:
            prompt["content"].append(
                {
                    "type": "input_image",
                    "image_url": i.base64_url(),
                }
            )

        prompt["content"].append({"type": "input_text", "text": query})

        response = self.client.responses.create(model=self._model, input=[prompt])

        return LLMResponse(
            text=response.output_text,
            raw=response,
        )
