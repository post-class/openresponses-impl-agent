from __future__ import annotations

from pathlib import Path

from openresponses_agent.core.environments import EnvironmentsFactory
from openresponses_agent.logics.files.thread_file_logic import ThreadFileLogic
from openresponses_agent.models.file_models import (
    ThreadFileDeleteResponseModel,
    ThreadFileListResponseModel,
)
from openresponses_agent.services.file.thread_file_service_models import (
    ThreadFileSaveInputModel,
)


class ThreadFileService:
    """Service layer that mediates thread file operations with the infrastructure layer."""

    def __init__(self) -> None:
        """Load environment settings and initialize the logic class."""
        environments = EnvironmentsFactory.create()
        base_dir = Path(environments.attachment_files_base_dir)
        self._logic = ThreadFileLogic(base_dir)

    async def save_files(
        self,
        service_input: ThreadFileSaveInputModel,
    ) -> ThreadFileListResponseModel:
        """Persist uploaded files and return their metadata.

        Args:
            service_input: Input payload that contains thread id and files.

        Returns:
            List of files after persistence.
        """
        return await self._logic.save_files(service_input)

    def list_files(
        self,
        *,
        thread_id: str,
    ) -> ThreadFileListResponseModel:
        """Return all files registered under a thread.

        Args:
            thread_id: Thread identifier.

        Returns:
            File metadata list.
        """
        return self._logic.list_files(thread_id=thread_id)

    def resolve_download_path(
        self,
        *,
        thread_id: str,
        relative_path: str,
    ) -> Path:
        """Resolve the download path for a stored file.

        Args:
            thread_id: Thread identifier.
            relative_path: Relative path inside the thread directory.

        Returns:
            Absolute file path.

        Raises:
            FileNotFoundError: Raised when the file does not exist.
        """
        return self._logic.resolve_download_path(
            thread_id=thread_id,
            relative_path=relative_path,
        )

    def delete_file(
        self,
        *,
        thread_id: str,
        relative_path: str,
    ) -> ThreadFileDeleteResponseModel:
        """Delete a file under the specified thread.

        Args:
            thread_id: Thread identifier.
            relative_path: Relative path inside the thread directory.

        Returns:
            Deletion result.
        """
        return self._logic.delete_file(
            thread_id=thread_id,
            relative_path=relative_path,
        )
