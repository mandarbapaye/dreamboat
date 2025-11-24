"""Anthropic Claude API client for signal analysis."""
import json
import logging
from typing import Any, Optional
import anthropic
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from config import ClaudeConfig

logger = logging.getLogger(__name__)


class ClaudeClient:
    """Client for interacting with Anthropic Claude API."""

    def __init__(self, config: ClaudeConfig):
        """Initialize Claude client."""
        self.config = config
        self.client = anthropic.Anthropic(api_key=config.api_key)
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        logger.info(f"Claude client initialized with model: {config.model}")

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((anthropic.APIConnectionError, anthropic.RateLimitError))
    )
    def _make_request(self, prompt: str, max_tokens: int = 2048) -> str:
        """Make a request to Claude API with retry logic."""
        try:
            response = self.client.messages.create(
                model=self.config.model,
                max_tokens=max_tokens,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            # Track token usage
            self.total_input_tokens += response.usage.input_tokens
            self.total_output_tokens += response.usage.output_tokens

            logger.debug(
                f"API call successful. Input tokens: {response.usage.input_tokens}, "
                f"Output tokens: {response.usage.output_tokens}"
            )

            return response.content[0].text

        except anthropic.APIError as e:
            logger.error(f"Claude API error: {e}")
            raise

    def _parse_json_response(self, response: str) -> Optional[dict | list]:
        """Parse JSON response from Claude, handling markdown code blocks."""
        try:
            # Remove markdown code blocks if present
            cleaned = response.strip()
            if cleaned.startswith("```"):
                # Remove first and last lines (```json and ```)
                lines = cleaned.split("\n")
                cleaned = "\n".join(lines[1:-1])

            # Try to parse JSON
            return json.loads(cleaned)

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            logger.debug(f"Response was: {response[:500]}")
            return None

    def generate_with_json_response(
        self,
        prompt: str,
        max_tokens: int = 2048
    ) -> Optional[dict | list]:
        """Generate response and parse as JSON."""
        response = self._make_request(prompt, max_tokens)
        return self._parse_json_response(response)

    def get_estimated_cost(self) -> float:
        """Calculate estimated API cost based on token usage."""
        # Pricing for Claude 3.5 Sonnet (as of Jan 2025)
        # Input: $3 per million tokens
        # Output: $15 per million tokens
        input_cost = (self.total_input_tokens / 1_000_000) * 3.0
        output_cost = (self.total_output_tokens / 1_000_000) * 15.0
        total_cost = input_cost + output_cost

        logger.info(
            f"Token usage - Input: {self.total_input_tokens:,}, "
            f"Output: {self.total_output_tokens:,}, "
            f"Estimated cost: ${total_cost:.2f}"
        )

        return total_cost

    def reset_token_tracking(self):
        """Reset token usage tracking."""
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        logger.debug("Token tracking reset")
