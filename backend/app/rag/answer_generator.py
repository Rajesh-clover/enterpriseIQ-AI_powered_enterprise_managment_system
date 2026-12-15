"""
RAG Answer Generator.

Generates grounded answers using the Ollama chat API.
"""

import httpx


class AnswerGenerator:
    """
    Generates answers using an Ollama-hosted LLM.

    Receives system and user messages prepared by
    prompt_templates.py and returns the generated answer.
    """

    def __init__(
        self,
        model_name: str,
        base_url: str = "http://localhost:11434",
        timeout: float = 180.0,
        temperature: float = 0.2,
    ):
        if not model_name or not model_name.strip():
            raise ValueError("Ollama model name is required.")

        if timeout <= 0:
            raise ValueError("Timeout must be positive.")

        if not 0 <= temperature <= 2:
            raise ValueError("Temperature must be between 0 and 2.")

        self.model_name = model_name.strip()
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.temperature = temperature

    def generate_answer(
        self,
        messages: list[dict[str, str]],
    ) -> str:
        """
        Generate an answer from the supplied conversation messages.

        Args:
            messages: System and user messages.

        Returns:
            Generated assistant response.
        """

        if not messages:
            raise ValueError("Messages cannot be empty.")

        for message in messages:
            if not isinstance(message, dict):
                raise TypeError("Each message must be a dictionary.")

            if message.get("role") not in {
                "system",
                "user",
                "assistant",
            }:
                raise ValueError("Invalid message role.")

            content = message.get("content")

            if not isinstance(content, str) or not content.strip():
                raise ValueError("Message content cannot be empty.")

        payload = {
            "model": self.model_name,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": self.temperature,
            },
        }

        try:
            response = httpx.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=self.timeout,
            )

            response.raise_for_status()

        except httpx.TimeoutException as exc:
            raise RuntimeError(
                "Ollama request timed out."
            ) from exc

        except httpx.HTTPStatusError as exc:
            raise RuntimeError(
                f"Ollama returned HTTP {exc.response.status_code}."
            ) from exc

        except httpx.RequestError as exc:
            raise RuntimeError(
                "Unable to connect to Ollama."
            ) from exc

        try:
            result = response.json()
        except ValueError as exc:
            raise RuntimeError(
                "Ollama returned an invalid JSON response."
            ) from exc

        message = result.get("message", {})
        answer = message.get("content")

        if not isinstance(answer, str) or not answer.strip():
            raise RuntimeError(
                "Ollama returned an empty answer."
            )

        return answer.strip()