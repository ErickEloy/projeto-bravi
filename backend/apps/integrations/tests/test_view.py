"""Tests for the ProductivityTipView endpoint."""

from unittest.mock import patch

import pytest
from django.urls import reverse

TIP_URL = reverse("productivity-tip")


@pytest.mark.django_db
class TestProductivityTipView:
    """Test suite for GET /api/integrations/tips/."""

    @patch("apps.integrations.views.ProductivityTipService.get_tip")
    def test_authenticated_returns_tip(self, mock_get_tip, auth_client):
        """Authenticated request returns 200 with quote data."""
        mock_get_tip.return_value = {
            "quote": "Test quote",
            "author": "Test Author",
        }
        client, _ = auth_client
        response = client.get(TIP_URL)
        assert response.status_code == 200
        assert response.data["quote"] == "Test quote"
        assert response.data["author"] == "Test Author"

    def test_unauthenticated_returns_401(self, api_client):
        """Unauthenticated request returns 401."""
        response = api_client.get(TIP_URL)
        assert response.status_code == 401
