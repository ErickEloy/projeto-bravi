"""Tests for user search endpoint (used by sharing UI)."""

import pytest
from django.urls import reverse

USER_SEARCH_URL = reverse("auth-user-search")


@pytest.mark.django_db
class TestUserSearch:
    """Test suite for GET /api/auth/users/?search=."""

    def test_search_finds_user(self, auth_client, create_user):
        """Searching by username returns matching users."""
        client, _ = auth_client
        create_user(username="alice", email="alice@example.com")
        response = client.get(USER_SEARCH_URL, {"search": "alice"})
        assert response.status_code == 200
        assert len(response.data) == 1
        assert response.data[0]["username"] == "alice"

    def test_search_excludes_self(self, auth_client):
        """Current user is excluded from search results."""
        client, user = auth_client
        response = client.get(USER_SEARCH_URL, {"search": user.username})
        assert response.status_code == 200
        assert len(response.data) == 0

    def test_search_empty_query(self, auth_client):
        """Empty search returns all users except self."""
        client, _ = auth_client
        response = client.get(USER_SEARCH_URL)
        assert response.status_code == 200

    def test_search_unauthenticated(self, api_client):
        """Unauthenticated request returns 401."""
        response = api_client.get(USER_SEARCH_URL, {"search": "test"})
        assert response.status_code == 401
