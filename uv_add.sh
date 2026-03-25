#!/usr/bin/env zsh

# Re-add libraries defined in pyproject.toml
uv add fastapi "uvicorn[standard]" openai pydantic pydantic-settings python-dotenv pyyaml "langfuse<3" python-multipart openresponses-impl-client-openai 

# dev dependencies
uv add --dev pytest pytest-asyncio

echo "Finished adding all dependencies."
