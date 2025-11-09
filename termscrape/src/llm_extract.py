"""LLM-based data extraction using Ollama."""

import json
import logging
from typing import Any, Dict, Optional

try:
    import ollama

    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False
    logger = logging.getLogger("termscrape")
    logger.warning(
        "Ollama not installed. LLM extraction disabled. "
        "Install with: pip install ollama"
    )


logger = logging.getLogger("termscrape")


class LLMExtractor:
    """Extract structured data from content using local LLM."""

    def __init__(self, model: str = "llama3"):
        """
        Initialize LLM extractor.

        Args:
            model: Ollama model name (e.g., 'llama3', 'mistral')

        Raises:
            RuntimeError: If Ollama is not available
        """
        if not OLLAMA_AVAILABLE:
            raise RuntimeError(
                "Ollama is not installed. Install with: pip install ollama"
            )

        self.model = model
        self._verify_model()

    def _verify_model(self) -> None:
        """Verify that the specified model is available."""
        try:
            # List available models
            models = ollama.list()
            model_names = [m["name"] for m in models.get("models", [])]

            if not any(self.model in name for name in model_names):
                logger.warning(
                    f"Model '{self.model}' not found locally. "
                    f"Available models: {model_names}"
                )
                logger.info(f"Attempting to pull model '{self.model}'...")
                # Model will be pulled on first use
        except Exception as e:
            logger.warning(f"Could not verify model availability: {e}")

    def extract(self, content: str, prompt: str) -> str:
        """
        Extract information from content using LLM.

        Args:
            content: Text content to extract from
            prompt: Extraction prompt (e.g., "Extract all product titles")

        Returns:
            LLM response as string
        """
        full_prompt = self._build_prompt(content, prompt)

        try:
            logger.info(f"Sending extraction request to {self.model}...")
            response = ollama.generate(model=self.model, prompt=full_prompt)

            result = response.get("response", "")
            logger.debug(f"LLM extraction complete ({len(result)} characters)")

            return result

        except Exception as e:
            logger.error(f"LLM extraction failed: {e}")
            raise RuntimeError(f"LLM extraction failed: {e}")

    def extract_structured(
        self, content: str, prompt: str, format: str = "json"
    ) -> Any:
        """
        Extract structured data and parse as JSON.

        Args:
            content: Text content to extract from
            prompt: Extraction prompt
            format: Expected output format ('json' or 'text')

        Returns:
            Parsed JSON object or text string
        """
        if format == "json":
            enhanced_prompt = (
                f"{prompt}\n\n"
                "Respond ONLY with valid JSON. No explanations."
            )
        else:
            enhanced_prompt = prompt

        result = self.extract(content, enhanced_prompt)

        if format == "json":
            try:
                return json.loads(result)
            except json.JSONDecodeError as e:
                logger.warning(f"Failed to parse JSON from LLM: {e}")
                # Try to extract JSON from markdown code blocks
                result = self._extract_json_from_markdown(result)
                return json.loads(result)

        return result

    def _build_prompt(self, content: str, user_prompt: str) -> str:
        """
        Build the full prompt for the LLM.

        Args:
            content: Content to extract from
            user_prompt: User's extraction instruction

        Returns:
            Complete prompt string
        """
        # Truncate content if too long (most models have context limits)
        max_content_length = 4000
        if len(content) > max_content_length:
            logger.warning(
                f"Content truncated from {len(content)} to "
                f"{max_content_length} characters"
            )
            content = content[:max_content_length] + "..."

        prompt = f"""You are a data extraction assistant. Extract information from the following content based on the user's request.

User Request: {user_prompt}

Content:
{content}

Provide the extracted information:"""

        return prompt

    def _extract_json_from_markdown(self, text: str) -> str:
        """
        Extract JSON from markdown code blocks.

        Args:
            text: Text potentially containing markdown code blocks

        Returns:
            Extracted JSON string
        """
        # Try to find JSON in ```json ``` blocks
        import re

        json_pattern = r"```(?:json)?\s*(\{.*?\}|\[.*?\])\s*```"
        matches = re.findall(json_pattern, text, re.DOTALL)

        if matches:
            return matches[0]

        # If no code blocks, return original
        return text


def extract_with_llm(
    content: str,
    prompt: str,
    model: str = "llama3",
    structured: bool = False,
) -> Any:
    """
    Convenience function for LLM extraction.

    Args:
        content: Content to extract from
        prompt: Extraction prompt
        model: Ollama model name
        structured: Return structured JSON if True

    Returns:
        Extracted data (string or dict)
    """
    if not OLLAMA_AVAILABLE:
        raise RuntimeError(
            "Ollama not available. Install with: pip install ollama"
        )

    extractor = LLMExtractor(model=model)

    if structured:
        return extractor.extract_structured(content, prompt, format="json")
    else:
        return extractor.extract(content, prompt)


def is_ollama_available() -> bool:
    """
    Check if Ollama is available.

    Returns:
        True if Ollama is installed and accessible
    """
    if not OLLAMA_AVAILABLE:
        return False

    try:
        ollama.list()
        return True
    except Exception:
        return False
