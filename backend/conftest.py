"""
Shared pytest fixtures for the backend test suite.

Provides reusable fixtures for API clients, user creation,
and authenticated clients used across all app test modules.
"""

import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient


@pytest.fixture
def api_client():
    """Return an unauthenticated DRF API test client."""
    return APIClient()


@pytest.fixture
def create_user(db):
    """
    Factory fixture to create users.

    Usage:
        user = create_user()
        user2 = create_user(username='other', email='other@example.com')
    """
    def _create(username="testuser", password="Str0ng!Pass123", email="test@example.com"):
        return User.objects.create_user(
            username=username, password=password, email=email
        )
    return _create


@pytest.fixture
def auth_client(api_client, create_user):
    """
    Return a tuple of (authenticated_api_client, user).

    Uses force_authenticate for speed — no real JWT round-trip.
    """
    user = create_user()
    api_client.force_authenticate(user=user)
    return api_client, user
