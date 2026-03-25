"""Tool that analyzes images using OpenAI multimodal models."""

from __future__ import annotations

import base64
from collections.abc import AsyncIterator
from pathlib import Path

from langfuse.decorators import observe

from openresponses_agent.core.app_globals import AppGlobals
from openresponses_agent.core.logger import LoggerFactory
from openresponses_agent.logics.client.app_client_factory import AppClientFactory
from openresponses_agent.logics.local_tools.local_tool_base import (
    LocalToolBase,
)
from openresponses_agent.logics.local_tools.local_tool_common import (
    LOCAL_TOOL_NAME_PREFIX,
)
from openresponses_agent.logics.nodes.client_execute_node import ClientExecuteNode
from openresponses_agent.models.app_models import StreamOutputModel
from openresponses_impl_core.models.openresponses_models import (
    CreateResponseBody,
    ImageDetail,
    InputImageContentParamAutoParam,
    InputTextContentParam,
    ItemParam,
    ResponseResource,
    UserMessageItemParam,
)


class OpenaiMultimodalTool(LocalToolBase):
    """Execute image analysis with OpenAI multimodal models."""

    def get_tool_name(self) -> str:
        """Return the tool name."""
        return LOCAL_TOOL_NAME_PREFIX + "openai_multimodal"

    def get_tool_spec(self) -> dict[str, object]:
        """Return the tool specification."""
        # Load app_config to fetch available models
        app_config = AppGlobals.get_config()
        available_models_str = ", ".join(app_config.available_models)
        default_model = app_config.openai_multimodal_tool_model_defalt

        tool_spec: dict[str, object] = {
            "type": "function",
            "name": self.get_tool_name(),
            "description": f"""
A tool to analyze images using OpenAI's multimodal models (e.g., GPT-4 Vision).
This tool can process multiple images and answer questions about them.

<Usage Timing>
- When you need to analyze or understand the content of images
- When you need to extract information from screenshots, diagrams, or photos
- When you need to answer questions about visual content
- When you need to compare multiple images
</Usage Timing>

<Parameter Descriptions>
- image_file_full_path_list: List of absolute file paths to the images to analyze
  - Must be valid file paths accessible from the server
  - Supports common image formats (JPEG, PNG, GIF, WebP)
  - Multiple images can be analyzed together
- user_message: The question or prompt about the images
  - Describe what you want to know about the images
  - Can reference specific images by their order in the list
- model: The OpenAI model to use (optional, uses app_config default if not specified)
  - Use models with vision capabilities (e.g., gpt-4o, gpt-4-turbo)
  - Available models: {available_models_str}
- detail: Image detail level (low/high/auto, default: auto)
  - low: Faster, less detailed analysis
  - high: Slower, more detailed analysis
  - auto: Model decides based on image size
</Parameter Descriptions>

<Important Notes>
- Images are encoded as base64 and sent to the OpenAI API
- Large images may take longer to process
- The tool returns a non-streaming response
- Ensure image files exist and are readable
</Important Notes>
""",
            "parameters": {
                "type": "object",
                "properties": {
                    "image_file_full_path_list": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of absolute file paths to the images to analyze",
                    },
                    "user_message": {
                        "type": "string",
                        "description": "The question or prompt about the images",
                    },
                    "model": {
                        "type": "string",
                        "description": "The OpenAI model to use (optional, uses app_config default if not specified)",
                        "default": {default_model},
                    },
                    "detail": {
                        "type": "string",
                        "enum": ["low", "high", "auto"],
                        "description": "Image detail level (default: auto)",
                        "default": "auto",
                    },
                },
                "required": ["image_file_full_path_list", "user_message"],
                "additionalProperties": False,
            },
        }
        return tool_spec

    @observe(
        capture_input=True,
        capture_output=True,
        name="OpenaiMultimodalTool.invoke",
    )
    async def invoke(  # type: ignore[override]
        self,
        image_file_full_path_list: list[str],
        user_message: str,
        model: str | None = None,
        detail: str = "auto",
    ) -> AsyncIterator[StreamOutputModel]:
        """Run image analysis via OpenAI multimodal models.

        Args:
            image_file_full_path_list: Absolute file paths for every image.
            user_message: Prompt or question about the images.
            model: Optional model override; falls back to app_config when None.
            detail: Detail level ("low", "high", or "auto").

        Yields:
            StreamOutputModel entries representing the result.
        """
        logger = LoggerFactory.get("OpenaiMultimodalTool")
        logger.info(
            f"openai_multimodal: starting image analysis with {len(image_file_full_path_list)} images"
        )

        try:
            # Retrieve app configuration
            app_config = AppGlobals.get_config()

            # Use default model when omitted
            if model is None:
                model = app_config.openai_multimodal_tool_model_defalt
                logger.info(f"openai_multimodal: using default model: {model}")

            # Ensure the requested model is available
            if model not in app_config.available_models:
                error_msg = (
                    f"Model '{model}' is not in available_models. "
                    f"Available models: {', '.join(app_config.available_models)}"
                )
                logger.error(f"openai_multimodal: {error_msg}")
                yield StreamOutputModel(
                    status=StreamOutputModel.STATUS_ERROR,
                    content={"message": error_msg},
                )
                return

            # Convert detail string to ImageDetail enum
            detail_enum = ImageDetail(detail)

            # Assemble payload with base64-encoded images
            content_parts: list[InputTextContentParam | InputImageContentParamAutoParam] = []

            # Start with the textual prompt
            content_parts.append(InputTextContentParam(type="input_text", text=user_message))

            # Encode each image
            for image_path in image_file_full_path_list:
                try:
                    image_url = self._encode_image_to_data_url(image_path)
                    content_parts.append(
                        InputImageContentParamAutoParam(
                            type="input_image",
                            image_url=image_url,
                            detail=detail_enum,
                        )
                    )
                    logger.info(f"openai_multimodal: encoded image: {image_path}")
                except Exception as exc:
                    error_msg = f"Failed to encode image {image_path}: {exc!s}"
                    logger.error(f"openai_multimodal: {error_msg}")
                    yield StreamOutputModel(
                        status=StreamOutputModel.STATUS_ERROR,
                        content={"message": error_msg},
                    )
                    return

            # Build the user message item
            user_message_item = UserMessageItemParam(
                type="message",
                role="user",
                content=content_parts,
            )

            # Wrap inside ItemParam
            item_param = ItemParam(root=user_message_item)

            # Prepare the CreateResponseBody
            request_body = CreateResponseBody(
                model=model,
                input=[item_param],
                stream=False,  # Force non-streaming mode
            )

            # Create a client instance
            base_client = AppClientFactory.create_client(request=request_body)
            client_node = ClientExecuteNode(base_client)

            # Execute the request
            logger.info("openai_multimodal: executing multimodal request")
            result = await client_node.invoke(request_body)

            # Expect a ResponseResource result
            if isinstance(result, ResponseResource):
                logger.info("openai_multimodal: multimodal analysis completed")
                yield StreamOutputModel(
                    status=StreamOutputModel.STATUS_COMPLETED,
                    content=result.model_dump(mode="json", exclude_none=True),
                )
            else:
                error_msg = "Unexpected response type from client"
                logger.error(f"openai_multimodal: {error_msg}")
                yield StreamOutputModel(
                    status=StreamOutputModel.STATUS_ERROR,
                    content={"message": error_msg},
                )

        except Exception as exc:
            logger.error(f"openai_multimodal: error during execution: {exc}")
            yield StreamOutputModel(
                status=StreamOutputModel.STATUS_ERROR,
                content={"message": f"Multimodal analysis failed: {exc!s}"},
            )

    def _encode_image_to_data_url(self, image_path: str) -> str:
        """Encode an image file into a base64 data URL.

        Args:
            image_path: Absolute path to the image file.

        Returns:
            Data URL string (e.g., `data:image/jpeg;base64,...`).

        Raises:
            FileNotFoundError: When the file is missing.
            ValueError: When the path is not a file or uses an unsupported format.
        """
        path = Path(image_path)

        # Validate that the path exists
        if not path.exists():
            raise FileNotFoundError(f"Image file not found: {image_path}")

        if not path.is_file():
            raise ValueError(f"Path is not a file: {image_path}")

        # Determine MIME type from extension
        suffix = path.suffix.lower()
        mime_type_map = {
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".png": "image/png",
            ".gif": "image/gif",
            ".webp": "image/webp",
        }

        mime_type = mime_type_map.get(suffix)
        if mime_type is None:
            raise ValueError(
                f"Unsupported image format: {suffix}. "
                f"Supported formats: {', '.join(mime_type_map.keys())}"
            )

        # Read the file and base64-encode it
        with path.open("rb") as image_file:
            image_data = image_file.read()
            base64_encoded = base64.b64encode(image_data).decode("utf-8")

        # Return as data URL
        return f"data:{mime_type};base64,{base64_encoded}"


__all__ = ["OpenaiMultimodalTool", "OpenaiMultimodalToolInputModel"]
