"""Tests for user registration endpoint."""

import pytest
from django.urls import reverse

REGISTER_URL = reverse("auth-register")


@pytest.mark.django_db
class TestRegistration:
    """Test suite for POST /api/auth/register/."""

    def test_register_success(self, api_client):
        """Successful registration returns 201 with user data."""
        data = {
            "username": "newuser",
            "email": "new@example.com",
            "password": "Str0ng!Pass123",
            "password_confirm": "Str0ng!Pass123",
        }
        response = api_client.post(REGISTER_URL, data)
        assert response.status_code == 201
        assert response.data["username"] == "newuser"
        assert response.data["email"] == "new@example.com"
        assert "password" not in response.data

    def test_register_duplicate_username(self, api_client, create_user):
        """Duplicate username returns 400."""
        create_user(username="existing")
        data = {
            "username": "existing",
            "email": "other@example.com",
            "password": "Str0ng!Pass123",
            "password_confirm": "Str0ng!Pass123",
        }
        response = api_client.post(REGISTER_URL, data)
        assert response.status_code == 400

    def test_register_password_mismatch(self, api_client):
        """Mismatched passwords return 400."""
        data = {
            "username": "newuser",
            "email": "new@example.com",
            "password": "Str0ng!Pass123",
            "password_confirm": "DifferentPass456",
        }
        response = api_client.post(REGISTER_URL, data)
        assert response.status_code == 400
        assert "password_confirm" in response.data

    def test_register_weak_password(self, api_client):
        """Weak password (too short / too common) returns 400."""
        data = {
            "username": "newuser",
            "email": "new@example.com",
            "password": "123",
            "password_confirm": "123",
        }
        response = api_client.post(REGISTER_URL, data)
        assert response.status_code == 400

    def test_register_missing_fields(self, api_client):
        """Missing required fields return 400."""
        response = api_client.post(REGISTER_URL, {})
        assert response.status_code == 400
        assert "username" in response.data
        assert "password" in response.data
