"""Tests for the ProductivityTipService (external API integration)."""

from unittest.mock import patch, MagicMock

import pytest
from requests.exceptions import ConnectionError as RequestsConnectionError

from apps.integrations.services import ProductivityTipService, FALLBACK_TIP


class TestProductivityTipService:
    """Test suite for ProductivityTipService.get_tip()."""

    @patch("apps.integrations.services.requests.get")
    def test_successful_api_call(self, mock_get):
        """Successful API response is parsed correctly."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {"q": "The only way to do great work is to love what you do.", "a": "Steve Jobs"}
        ]
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        service = ProductivityTipService()
        result = service.get_tip()

        assert result["quote"] == "The only way to do great work is to love what you do."
        assert result["author"] == "Steve Jobs"
        mock_get.assert_called_once_with(
            ProductivityTipService.API_URL, timeout=ProductivityTipService.TIMEOUT
        )

    @patch("apps.integrations.services.requests.get")
    def test_connection_error_returns_fallback(self, mock_get):
        """Connection error returns the fallback tip."""
        mock_get.side_effect = RequestsConnectionError("Connection refused")

        service = ProductivityTipService()
        result = service.get_tip()

        assert result == FALLBACK_TIP

    @patch("apps.integrations.services.requests.get")
    def test_malformed_json_returns_fallback(self, mock_get):
        """Malformed JSON response returns the fallback tip."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"unexpected": "structure"}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        service = ProductivityTipService()
        result = service.get_tip()

        assert result == FALLBACK_TIP
