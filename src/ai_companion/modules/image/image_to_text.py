import base64
import logging
import os
from typing import Union

import google.generativeai as genai

from ai_companion.core.exceptions import ImageToTextError
from ai_companion.settings import settings


class ImageToText:
    """A class to handle image-to-text conversion using Gemini."""

    REQUIRED_ENV_VARS = ["GOOGLE_API_KEY"]

    def __init__(self):
        """Initialize the ImageToText class and validate environment variables."""
        self._validate_env_vars()
        genai.configure(api_key=settings.GOOGLE_API_KEY)
        self.logger = logging.getLogger(__name__)

    def _validate_env_vars(self) -> None:
        """Validate that all required environment variables are set."""
        missing_vars = [var for var in self.REQUIRED_ENV_VARS if not os.getenv(var)]
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")

    async def analyze_image(self, image_data: Union[str, bytes], prompt: str = "") -> str:
        """Analyze an image using Gemini.

        Args:
            image_data: Either a file path (str) or binary image data (bytes)
            prompt: Optional prompt to guide the image analysis

        Returns:
            str: Description or analysis of the image

        Raises:
            ValueError: If the image data is empty or invalid
            ImageToTextError: If the image analysis fails
        """
        try:
            if isinstance(image_data, str):
                # Assume it's a file path
                with open(image_data, "rb") as f:
                    image_bytes = f.read()
            elif isinstance(image_data, bytes):
                image_bytes = image_data
            else:
                raise ValueError("image_data must be a file path (str) or bytes")

            if not image_bytes:
                raise ValueError("Image data cannot be empty")

            # Encode to base64
            image_b64 = base64.b64encode(image_bytes).decode('utf-8')

            model = genai.GenerativeModel(settings.ITT_MODEL_NAME)
            response = model.generate_content([
                {"mime_type": "image/jpeg", "data": image_b64},
                prompt or "Describe this image."
            ])

            if response.text:
                return response.text.strip()
            else:
                raise ImageToTextError("Image analysis failed: No text returned")

        except Exception as e:
            self.logger.error(f"Image analysis failed: {str(e)}")
            raise ImageToTextError(f"Image analysis failed: {str(e)}") from e
