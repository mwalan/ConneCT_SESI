import base64
import mimetypes
import os
import pickle
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional


@dataclass
class FileData:
    data: bytes
    mime_type: str
    path: Optional[str] = None

    @classmethod
    def from_path(cls, path: str, mime_type: Optional[str] = None):
        p = Path(path)
        data = p.read_bytes()
        mime = (
            mime_type or mimetypes.guess_type(p.name)[0] or "application/octet-stream"
        )
        return cls(data, mime, path)

    @classmethod
    def from_bytes(cls, data: bytes, mime_type: Optional[str] = None):
        return cls(data, mime_type or "application/octet-stream")

    def base64(self, encoding="utf-8") -> str:
        return base64.b64encode(self.data).decode(encoding)

    def base64_url(self) -> str:
        return f"data:{self.mime_type};base64,{self.base64()}"
