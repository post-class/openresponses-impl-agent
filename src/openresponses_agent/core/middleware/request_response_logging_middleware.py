from __future__ import annotations

import time

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

from openresponses_agent.core.logger import LoggerFactory


class RequestResponseLoggingMiddleware(BaseHTTPMiddleware):
    _MULTIPART_HEADER_PREFIXES = (
        b"Content-Disposition:",
        b"Content-Type:",
    )

    def __init__(self, app, body_limit: int) -> None:
        super().__init__(app)
        self._logger = LoggerFactory.get(self.__class__.__name__)
        self._body_limit = body_limit

    async def dispatch(self, request: Request, call_next):
        request_body = await request.body()
        request = self._rebuild_request(request, request_body)

        start_at = time.perf_counter()
        response = await call_next(request)
        elapsed_ms = (time.perf_counter() - start_at) * 1000

        self._logger.info(
            "%s %s status=%s elapsed_ms=%.2f req_body=%s",
            request.method,
            request.url.path,
            response.status_code,
            elapsed_ms,
            self._format_request_body(request, request_body),
        )
        return response

    def _format_request_body(self, request: Request, body: bytes) -> str:
        content_type = request.headers.get("content-type", "")
        if "multipart/form-data" in content_type:
            return self._extract_multipart_headers(body)
        return self._truncate_body(body)

    def _truncate_body(self, body: bytes) -> str:
        decoded = body.decode("utf-8", errors="replace")
        if len(decoded) <= self._body_limit:
            return decoded
        return f"{decoded[: self._body_limit]}...(truncated)"

    def _extract_multipart_headers(self, body: bytes) -> str:
        lines: list[str] = []
        for raw_line in body.splitlines():
            stripped = raw_line.strip()
            if any(
                stripped.startswith(prefix)
                for prefix in self._MULTIPART_HEADER_PREFIXES
            ):
                lines.append(stripped.decode("utf-8", errors="replace"))

        if len(lines) == 0:
            return "[multipart headers omitted]"

        joined = "\n".join(lines)
        if len(joined) <= self._body_limit:
            return joined
        return f"{joined[: self._body_limit]}...(truncated)"

    @staticmethod
    def _rebuild_request(request: Request, body: bytes) -> Request:
        async def receive() -> dict[str, object]:
            return {"type": "http.request", "body": body, "more_body": False}

        return Request(request.scope, receive)
