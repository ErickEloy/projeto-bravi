"""Tests for JWT authentication endpoints (login and refresh)."""

import pytest
from django.urls import reverse

LOGIN_URL = reverse("auth-login")
REFRESH_URL = reverse("auth-refresh")


@pytest.mark.django_db
class TestLogin:
    """Test suite for POST /api/auth/login/."""

    def test_login_success(self, api_client, create_user):
        """Valid credentials return access and refresh tokens."""
        create_user(username="loginuser", password="Str0ng!Pass123")
        data = {"username": "loginuser", "password": "Str0ng!Pass123"}
        response = api_client.post(LOGIN_URL, data)
        assert response.status_code == 200
        assert "access" in response.data
        assert "refresh" in response.data

    def test_login_invalid_credentials(self, api_client, create_user):
        """Invalid password returns 401."""
        create_user(username="loginuser", password="Str0ng!Pass123")
        data = {"username": "loginuser", "password": "WrongPassword"}
        response = api_client.post(LOGIN_URL, data)
        assert response.status_code == 401


@pytest.mark.django_db
class TestTokenRefresh:
    """Test suite for POST /api/auth/refresh/."""

    def test_refresh_success(self, api_client, create_user):
        """Valid refresh token returns a new access token."""
        create_user(username="refreshuser", password="Str0ng!Pass123")
        login_response = api_client.post(
            LOGIN_URL, {"username": "refreshuser", "password": "Str0ng!Pass123"}
        )
        refresh_token = login_response.data["refresh"]
        response = api_client.post(REFRESH_URL, {"refresh": refresh_token})
        assert response.status_code == 200
        assert "access" in response.data

    def test_refresh_invalid_token(self, api_client):
        """Invalid refresh token returns 401."""
        response = api_client.post(REFRESH_URL, {"refresh": "invalid-token"})
        assert response.status_code == 401
