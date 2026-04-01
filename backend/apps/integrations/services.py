"""
Service layer for external API integrations.

All external HTTP calls are isolated here, keeping views thin
and enabling easy mocking in tests.
"""

import logging
from json import JSONDecodeError

import requests
from requests.exceptions import RequestException

logger = logging.getLogger(__name__)

FALLBACK_TIP = {
    "quote": "Stay focused and keep going!",
    "author": "System",
}


class ProductivityTipService:
    """
    Fetches a random motivational quote from ZenQuotes.io.

    Returns a dict with 'quote' and 'author' keys.
    Falls back gracefully on any failure (network, timeout, bad JSON).
    """

    API_URL = "https://zenquotes.io/api/random"
    TIMEOUT = 5  # seconds

    def get_tip(self) -> dict:
        """
        Fetch a random productivity tip / motivational quote.

        Returns:
            dict: {"quote": "...", "author": "..."}
        """
        try:
            response = requests.get(self.API_URL, timeout=self.TIMEOUT)
            response.raise_for_status()
            data = response.json()
            return {
                "quote": data[0]["q"],
                "author": data[0]["a"],
            }
        except (RequestException, KeyError, IndexError, JSONDecodeError) as exc:
            logger.warning("Failed to fetch productivity tip: %s", exc)
            return FALLBACK_TIP.copy()
