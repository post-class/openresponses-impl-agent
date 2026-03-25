from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class ThreadFileItemModel(BaseModel):
    model_config = ConfigDict(frozen=True)

    filename: str
    relative_path: str
    size_bytes: int
    updated_at: str


class ThreadFileListResponseModel(BaseModel):
    model_config = ConfigDict(frozen=True)

    thread_id: str
    files: list[ThreadFileItemModel]


class ThreadFileDeleteResponseModel(BaseModel):
    model_config = ConfigDict(frozen=True)

    thread_id: str
    filename: str
    relative_path: str
    deleted: bool
