from __future__ import annotations

from pydantic import BaseModel

from openresponses_impl_core.models.openresponses_models import CreateResponseBody


class ResponsesServiceInput(BaseModel):
    request: CreateResponseBody
