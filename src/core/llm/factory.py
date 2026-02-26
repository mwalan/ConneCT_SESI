from __future__ import annotations

from typing import Generic, Type, TypeVar

from .chatgpt import Chatgpt
from .gemini import Gemini
from .types import LLMProvider

T = TypeVar("T")


class Factory(Generic[T]):
    def __init__(self):
        self._registry: dict[str, Type[T]] = {}

    def register(self, name: str, cls: Type[T]) -> None:
        self._registry[name.lower()] = cls

    def build(self, name: str, config, **kwargs) -> T:
        try:
            cls = self._registry[name.lower()]
        except KeyError:
            raise NotImplementedError(
                f"Unknown type '{name}'. Available: {list(self._registry)}"
            )
        return cls(config[name.lower()], **kwargs)


LLMFactory: Factory[LLMProvider] = Factory()
LLMFactory.register("chatgpt", Chatgpt)
LLMFactory.register("gemini", Gemini)
