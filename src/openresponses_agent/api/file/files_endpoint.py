from __future__ import annotations

from fastapi import APIRouter, File, HTTPException, Query, UploadFile, status
from fastapi.responses import FileResponse
from langfuse.decorators import observe

from openresponses_agent.api.file.fastapi_upload_file_adapter import (
    FastApiUploadFileAdapter,
)
from openresponses_agent.models.file_models import (
    ThreadFileDeleteResponseModel,
    ThreadFileListResponseModel,
)
from openresponses_agent.services.file.thread_file_service import ThreadFileService
from openresponses_agent.services.file.thread_file_service_models import (
    ThreadFileSaveInputModel,
)


class FilesEndpoint:
    def __init__(self) -> None:
        pass

    def build_router(self) -> APIRouter:
        router = APIRouter(tags=["file"])
        router.add_api_route(
            "/file/upload",
            self.upload_files,
            methods=["POST"],
            response_model=ThreadFileListResponseModel,
        )
        router.add_api_route(
            "/file/list",
            self.list_files,
            methods=["GET"],
            response_model=ThreadFileListResponseModel,
        )
        router.add_api_route(
            "/file/download",
            self.download_file,
            methods=["GET"],
        )
        router.add_api_route(
            "/file/delete",
            self.delete_file,
            methods=["DELETE"],
            response_model=ThreadFileDeleteResponseModel,
        )
        return router

    @observe(capture_input=True, capture_output=True, name="FilesEndpoint.upload_files")
    async def upload_files(
        self,
        *,
        thread_id: str = Query(...),
        files: list[UploadFile] = File(...),
    ) -> ThreadFileListResponseModel:
        if len(files) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="files are required.",
            )
        service = ThreadFileService()
        try:
            service_input = ThreadFileSaveInputModel(
                thread_id=thread_id,
                files=[FastApiUploadFileAdapter(upload_file) for upload_file in files],
            )
            return await service.save_files(service_input)
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(exc),
            ) from exc

    @observe(capture_input=True, capture_output=True, name="FilesEndpoint.list_files")
    async def list_files(
        self,
        *,
        thread_id: str = Query(...),
    ) -> ThreadFileListResponseModel:
        service = ThreadFileService()
        try:
            return service.list_files(thread_id=thread_id)
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(exc),
            ) from exc

    @observe(capture_input=True, capture_output=False, name="FilesEndpoint.download_file")
    async def download_file(
        self,
        *,
        thread_id: str = Query(...),
        relative_path: str = Query(...),
    ) -> FileResponse:
        service = ThreadFileService()
        try:
            file_path = service.resolve_download_path(
                thread_id=thread_id,
                relative_path=relative_path,
            )
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(exc),
            ) from exc
        except FileNotFoundError as exc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"file not found: {exc.args[0]}",
            ) from exc

        return FileResponse(path=file_path, filename=file_path.name)

    @observe(capture_input=True, capture_output=True, name="FilesEndpoint.delete_file")
    async def delete_file(
        self,
        *,
        thread_id: str = Query(...),
        relative_path: str = Query(...),
    ) -> ThreadFileDeleteResponseModel:
        service = ThreadFileService()
        try:
            return service.delete_file(
                thread_id=thread_id,
                relative_path=relative_path,
            )
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(exc),
            ) from exc
        except FileNotFoundError as exc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"file not found: {exc.args[0]}",
            ) from exc
