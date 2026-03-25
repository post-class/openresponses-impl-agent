"""Common functionality for built-in tools.

Module for centrally managing allowed directories for file operations.
- Avoids hardcoded path strings by managing them centrally here.
- Add directories to `ALLOWED_DIR_WRITE` as needed.
"""

from __future__ import annotations

from pathlib import Path

# Prefix for built-in tool names
LOCAL_TOOL_NAME_PREFIX = "local_"

# Common status definitions (for tool return values)
STATUS_OK: str = "ok"
STATUS_ERROR: str = "error"


class ToolException(Exception):
    """Exception class for tool execution.

    Represents errors that occur during tool execution.
    """


# List of directories allowed for writing (absolute paths recommended at the beginning)
# Example: ["/tmp", "/var/tmp", "/home/user/work"]
ALLOWED_DIR_WRITE: list[str] = ["/tmp"]


def is_write_allowed(path: Path) -> bool:
    """Return True if specified `path` is under an allowed directory.

    - `path` is expected to be a resolved absolute path.
    - Allows if under any directory in `ALLOWED_DIR_WRITE`.

    Args:
        path: Path to validate (absolute path recommended)

    Returns:
        True if under allowed directory, False otherwise

    """

    for base in ALLOWED_DIR_WRITE:
        try:
            base_path = Path(base).expanduser().resolve()
        except Exception:
            # Continue checking other candidates even if config value is invalid
            continue

        try:
            # Python 3.11+ can use is_relative_to
            if path.is_relative_to(base_path):
                return True
        except AttributeError:
            # For compatibility: check using relative_to exception
            try:
                path.relative_to(base_path)
                return True
            except Exception:
                pass

    return False


__all__ = [
    "ALLOWED_DIR_WRITE",
    "STATUS_ERROR",
    "STATUS_OK",
    "ToolException",
    "is_write_allowed",
]
