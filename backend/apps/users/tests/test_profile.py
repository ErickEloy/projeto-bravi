"""Tests for the user profile endpoint."""

import pytest
from django.urls import reverse

ME_URL = reverse("auth-me")


@pytest.mark.django_db
class TestMeEndpoint:
    """Test suite for GET /api/auth/me/."""

    def test_me_authenticated(self, auth_client):
        """Authenticated user gets their profile."""
        client, user = auth_client
        response = client.get(ME_URL)
        assert response.status_code == 200
        assert response.data["id"] == user.pk
        assert response.data["username"] == user.username
        assert response.data["email"] == user.email

    def test_me_unauthenticated(self, api_client):
        """Unauthenticated request returns 401."""
        response = api_client.get(ME_URL)
        assert response.status_code == 401
