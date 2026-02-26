from typing import List

from google import genai
from google.genai import types
from PIL import Image

from src.core.files import FileData

from .types import LLMProvider, LLMResponse


class Gemini(LLMProvider):

    def __init__(self, config):
        self.client = genai.Client(api_key=config["api_key"])
        self._temperature = config["temperature"]
        self._model = config["model"]

    def generate(
        self,
        query: str,
        imgs: List[FileData] | None = None,
        files: List[FileData] | None = None,
    ) -> LLMResponse:

        imgs = imgs or []
        files = files or []

        contents = []

        for f in files + imgs:
            contents.append(
                types.Part.from_bytes(
                    data=f.data,
                    mime_type=f.mime_type,
                )
            )

        contents.append(query)

        response = self.client.models.generate_content(
            model=self._model,
            contents=contents,
            config={"temperature": self._temperature},
        )

        parts = response.candidates[0].content.parts
        answer_text = "\n".join([t.text for t in parts])

        return LLMResponse(
            text=answer_text,
            raw=response,
        )
