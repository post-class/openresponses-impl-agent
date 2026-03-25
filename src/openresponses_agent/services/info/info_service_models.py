from __future__ import annotations

from pydantic import BaseModel


class InfoServiceInput(BaseModel):
    """Input model for InfoService.

    Note:
        No parameters are currently required, but the class is defined for future extensibility.
    """
