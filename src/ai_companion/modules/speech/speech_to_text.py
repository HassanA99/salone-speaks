import os
import tempfile

import google.generativeai as genai

from ai_companion.core.exceptions import SpeechToTextError
from ai_companion.settings import settings


class SpeechToText:
    """A class to handle speech-to-text conversion using Gemini."""

    # Required environment variables
    REQUIRED_ENV_VARS = ["GOOGLE_API_KEY"]

    def __init__(self):
        """Initialize the SpeechToText class and validate environment variables."""
        self._validate_env_vars()
        genai.configure(api_key=settings.GOOGLE_API_KEY)

    def _validate_env_vars(self) -> None:
        """Validate that all required environment variables are set."""
        missing_vars = [var for var in self.REQUIRED_ENV_VARS if not os.getenv(var)]
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")

    async def transcribe(self, audio_data: bytes) -> str:
        """Convert speech to text using Gemini.

        Args:
            audio_data: Binary audio data

        Returns:
            str: Transcribed text

        Raises:
            ValueError: If the audio file is empty or invalid
            RuntimeError: If the transcription fails
        """
        if not audio_data:
            raise ValueError("Audio data cannot be empty")

        try:
            # Create a temporary file for the audio
            with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_file:
                temp_file.write(audio_data)
                temp_file_path = temp_file.name

            # Upload the audio file
            audio_file = genai.upload_file(temp_file_path)

            # Use Gemini to transcribe
            model = genai.GenerativeModel(settings.STT_MODEL_NAME)
            response = model.generate_content([
                "Transcribe this audio to text.",
                audio_file
            ])

            # Clean up
            os.unlink(temp_file_path)

            if response.text:
                return response.text.strip()
            else:
                raise RuntimeError("Transcription failed: No text returned")

        except Exception as e:
            raise SpeechToTextError(f"Transcription failed: {str(e)}") from e
