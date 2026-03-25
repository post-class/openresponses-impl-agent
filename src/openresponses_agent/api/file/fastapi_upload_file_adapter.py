from __future__ import annotations

from fastapi import UploadFile

from openresponses_agent.services.file.thread_file_service_models import (
    ThreadUploadFilePort,
)


class FastApiUploadFileAdapter(ThreadUploadFilePort):
    def __init__(self, upload_file: UploadFile) -> None:
        self._upload_file = upload_file

    @property
    def filename(self) -> str | None:
        return self._upload_file.filename

    async def read(self, size: int = -1) -> bytes:
        return await self._upload_file.read(size)

    async def close(self) -> None:
        await self._upload_file.close()
