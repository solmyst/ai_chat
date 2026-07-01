"""AI provider interface. Every provider takes a prompt, returns parsed JSON."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class AIProviderError(Exception):
    """Raised for any provider failure — bad key, rate limit, malformed response, etc."""


class AIProvider(ABC):
    name: str

    @abstractmethod
    def generate_json(self, prompt: str) -> dict[str, Any]:
        """Send the prompt to the model and return the parsed JSON response.

        Must raise AIProviderError (with a clear, user-facing message) on any
        failure — auth, network, rate limit, or a response that isn't valid
        JSON.
        """
        raise NotImplementedError
