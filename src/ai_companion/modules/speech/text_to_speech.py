import os

import google.generativeai as genai

from ai_companion.core.exceptions import TextToSpeechError
from ai_companion.settings import settings


class TextToSpeech:
    """A class to handle text-to-speech conversion using Gemini."""

    def __init__(self):
        """Initialize the TextToSpeech class."""
        genai.configure(api_key=settings.GOOGLE_API_KEY)

    async def synthesize(self, text: str) -> bytes:
        """Convert text to speech using Gemini.

        Args:
            text: Text to convert to speech

        Returns:
            bytes: Audio data

        Raises:
            ValueError: If the input text is empty
            TextToSpeechError: If the text-to-speech conversion fails
        """
        if not text.strip():
            raise ValueError("Input text cannot be empty")

        try:
            model = genai.GenerativeModel(settings.TTS_MODEL_NAME)
            response = model.generate_content([
                f"Generate speech for the following text: {text}",
                "Output as audio."
            ])

            # Assuming response has audio
            # Gemini speech generation returns audio bytes
            if hasattr(response, 'audio') and response.audio:
                return response.audio
            else:
                raise TextToSpeechError("TTS failed: No audio returned")

        except Exception as e:
            raise TextToSpeechError(f"Text-to-speech conversion failed: {str(e)}") from e
