from __future__ import annotations

from abc import ABC, abstractmethod

from pydantic import BaseModel, ConfigDict


class ThreadUploadFilePort(ABC):
    @property
    @abstractmethod
    def filename(self) -> str | None:
        """Return the original filename uploaded by the client."""

    @abstractmethod
    async def read(self, size: int = -1) -> bytes:
        """Read file contents in chunks."""

    @abstractmethod
    async def close(self) -> None:
        """Release the underlying resource."""


class ThreadFileSaveInputModel(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    thread_id: str
    files: list[ThreadUploadFilePort]
