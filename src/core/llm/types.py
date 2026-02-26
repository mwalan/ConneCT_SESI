from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional

from PIL import Image

from src.core.files import FileData


@dataclass
class LLMResponse:
    text: str
    raw: Optional[object] = None


class LLMProvider(ABC):
    @abstractmethod
    def generate(
        self,
        query: str,
        model: str,
        imgs: List[FileData] | None = None,
        files: List[FileData] | None = None,
    ) -> LLMResponse:
        raise NotImplementedError()
