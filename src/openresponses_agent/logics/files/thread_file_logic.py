from __future__ import annotations

import re
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath

from openresponses_agent.core.logger import LoggerFactory
from openresponses_agent.models.file_models import (
    ThreadFileDeleteResponseModel,
    ThreadFileItemModel,
    ThreadFileListResponseModel,
)
from openresponses_agent.services.file.thread_file_service_models import (
    ThreadFileSaveInputModel,
    ThreadUploadFilePort,
)


class ThreadFileLogic:
    """Business logic that manages per-thread file operations."""

    _THREAD_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
    _USER_UPLOAD_DIR_NAME = "user_upload_files"

    def __init__(self, base_dir: Path) -> None:
        """Initialize logic with the base directory used for persistence."""
        self._base_dir = base_dir
        self._logger = LoggerFactory.get("ThreadFileLogic")

    async def save_files(
        self,
        service_input: ThreadFileSaveInputModel,
    ) -> ThreadFileListResponseModel:
        """Persist uploaded files for the requested thread and return the list."""
        normalized_thread_id = self._validate_thread_id(service_input.thread_id)
        thread_dir = self._resolve_upload_dir(normalized_thread_id)
        thread_dir.mkdir(parents=True, exist_ok=True)

        for upload_file in service_input.files:
            try:
                normalized_filename = self._normalize_upload_filename(upload_file.filename)
                destination_path = self._resolve_unique_path(thread_dir, normalized_filename)
                await self._write_upload_file(
                    upload_file=upload_file,
                    destination_path=destination_path,
                )
                self._logger.info(f"File saved: {destination_path.absolute()}")
            finally:
                await upload_file.close()

        return self.list_files(thread_id=normalized_thread_id)

    def list_files(
        self,
        *,
        thread_id: str,
    ) -> ThreadFileListResponseModel:
        """Return every file stored under a thread."""
        normalized_thread_id = self._validate_thread_id(thread_id)
        thread_root_dir = self._resolve_thread_root(normalized_thread_id)
        if not thread_root_dir.exists():
            return ThreadFileListResponseModel(thread_id=normalized_thread_id, files=[])

        file_items = [
            self._build_file_item(thread_root_dir=thread_root_dir, file_path=path)
            for path in thread_root_dir.rglob("*")
            if path.is_file()
        ]
        file_items.sort(key=lambda item: (item.updated_at, item.relative_path), reverse=True)
        return ThreadFileListResponseModel(thread_id=normalized_thread_id, files=file_items)

    def resolve_download_path(
        self,
        *,
        thread_id: str,
        relative_path: str,
    ) -> Path:
        """Resolve a download path for an existing file."""
        normalized_thread_id = self._validate_thread_id(thread_id)
        normalized_relative_path = self._validate_relative_path(relative_path)
        thread_root_dir = self._resolve_thread_root(normalized_thread_id)
        return self._resolve_existing_file_path(
            thread_root_dir=thread_root_dir,
            relative_path=normalized_relative_path,
        )

    def delete_file(
        self,
        *,
        thread_id: str,
        relative_path: str,
    ) -> ThreadFileDeleteResponseModel:
        """Delete a file stored under the specified thread."""
        normalized_thread_id = self._validate_thread_id(thread_id)
        normalized_relative_path = self._validate_relative_path(relative_path)
        file_path = self.resolve_download_path(
            thread_id=normalized_thread_id,
            relative_path=normalized_relative_path,
        )
        file_path.unlink()
        self._logger.info(f"File deleted: {file_path.absolute()}")
        return ThreadFileDeleteResponseModel(
            thread_id=normalized_thread_id,
            filename=file_path.name,
            relative_path=normalized_relative_path,
            deleted=True,
        )

    def _validate_thread_id(self, thread_id: str) -> str:
        """Validate and sanitize a thread_id."""
        candidate = thread_id.strip()
        if not candidate:
            raise ValueError("thread_id is required.")
        if "/" in candidate or "\\" in candidate or candidate in {".", ".."}:
            raise ValueError("thread_id contains invalid path characters.")
        if not self._THREAD_ID_PATTERN.fullmatch(candidate):
            raise ValueError("thread_id contains unsupported characters.")
        return candidate

    def _validate_relative_path(self, relative_path: str) -> str:
        """Validate and normalize a relative path within a thread."""
        candidate = relative_path.strip()
        if not candidate:
            raise ValueError("relative_path is required.")
        if "\\" in candidate:
            raise ValueError("relative_path contains invalid path characters.")

        normalized_path = PurePosixPath(candidate)
        if normalized_path.is_absolute():
            raise ValueError("relative_path contains invalid path characters.")
        if any(part in {"", ".", ".."} for part in normalized_path.parts):
            raise ValueError("relative_path contains invalid path characters.")
        normalized_relative_path = normalized_path.as_posix()
        if not normalized_relative_path:
            raise ValueError("relative_path contains invalid path characters.")
        return normalized_relative_path

    def _normalize_upload_filename(self, filename: str | None) -> str:
        """Normalize an uploaded filename."""
        candidate = Path(filename or "upload").name.strip()
        if not candidate or candidate in {".", ".."}:
            return "upload"
        return candidate

    def _resolve_thread_root(self, thread_id: str) -> Path:
        """Return the path to the thread root directory."""
        return self._base_dir / thread_id

    def _resolve_upload_dir(self, thread_id: str) -> Path:
        """Return the directory used for uploaded files."""
        return self._resolve_thread_root(thread_id) / self._USER_UPLOAD_DIR_NAME

    def _resolve_unique_path(self, thread_dir: Path, filename: str) -> Path:
        """Generate a unique file path, appending a sequence number if needed."""
        candidate_path = thread_dir / filename
        if not candidate_path.exists():
            return candidate_path

        source_path = Path(filename)
        stem = source_path.stem or source_path.name or "upload"
        suffix = source_path.suffix
        sequence = 1
        while True:
            candidate_path = thread_dir / f"{stem}_{sequence}{suffix}"
            if not candidate_path.exists():
                return candidate_path
            sequence += 1

    async def _write_upload_file(
        self,
        *,
        upload_file: ThreadUploadFilePort,
        destination_path: Path,
    ) -> None:
        """Write the uploaded file to disk."""
        with destination_path.open("wb") as output_file:
            while True:
                chunk = await upload_file.read(1024 * 1024)
                if not chunk:
                    break
                output_file.write(chunk)

    def _resolve_existing_file_path(self, *, thread_root_dir: Path, relative_path: str) -> Path:
        """Safely resolve an existing file under the thread root."""
        candidate_path = (thread_root_dir / Path(*PurePosixPath(relative_path).parts)).resolve()
        thread_root_resolved = thread_root_dir.resolve()
        try:
            candidate_path.relative_to(thread_root_resolved)
        except ValueError as exc:
            raise ValueError("relative_path contains invalid path characters.") from exc
        if not candidate_path.is_file():
            raise FileNotFoundError(relative_path)
        return candidate_path

    def _build_file_item(self, *, thread_root_dir: Path, file_path: Path) -> ThreadFileItemModel:
        """Construct the ThreadFileItemModel for a stored file."""
        stat = file_path.stat()
        updated_at = datetime.fromtimestamp(stat.st_mtime, tz=UTC).isoformat()
        return ThreadFileItemModel(
            filename=file_path.name,
            relative_path=file_path.relative_to(thread_root_dir).as_posix(),
            size_bytes=stat.st_size,
            updated_at=updated_at,
        )

