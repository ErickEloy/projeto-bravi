"""Tests for Category CRUD operations."""

import pytest
from django.urls import reverse

from apps.categories.models import Category

LIST_URL = reverse("category-list")


def detail_url(category_id):
    return reverse("category-detail", kwargs={"pk": category_id})


@pytest.mark.django_db
class TestCategoryCreate:
    """Test suite for POST /api/categories/."""

    def test_create_category(self, auth_client):
        """Authenticated user can create a category."""
        client, user = auth_client
        response = client.post(LIST_URL, {"name": "Work"})
        assert response.status_code == 201
        assert response.data["name"] == "Work"
        assert Category.objects.filter(owner=user, name="Work").exists()

    def test_create_duplicate_name(self, auth_client):
        """Duplicate category name for the same owner returns 400."""
        client, user = auth_client
        Category.objects.create(name="Work", owner=user)
        response = client.post(LIST_URL, {"name": "Work"})
        assert response.status_code == 400

    def test_create_unauthenticated(self, api_client):
        """Unauthenticated request returns 401."""
        response = api_client.post(LIST_URL, {"name": "Work"})
        assert response.status_code == 401


@pytest.mark.django_db
class TestCategoryList:
    """Test suite for GET /api/categories/."""

    def test_list_own_categories(self, auth_client):
        """User only sees their own categories."""
        client, user = auth_client
        Category.objects.create(name="Work", owner=user)
        Category.objects.create(name="Personal", owner=user)
        response = client.get(LIST_URL)
        assert response.status_code == 200
        assert len(response.data) == 2

    def test_cannot_see_other_users_categories(self, auth_client, create_user):
        """User cannot see categories owned by other users."""
        client, user = auth_client
        other = create_user(username="other", email="other@example.com")
        Category.objects.create(name="Other's Category", owner=other)
        Category.objects.create(name="My Category", owner=user)
        response = client.get(LIST_URL)
        assert response.status_code == 200
        assert len(response.data) == 1
        assert response.data[0]["name"] == "My Category"


@pytest.mark.django_db
class TestCategoryUpdate:
    """Test suite for PUT /api/categories/{id}/."""

    def test_update_own_category(self, auth_client):
        """Owner can update their category."""
        client, user = auth_client
        cat = Category.objects.create(name="Work", owner=user)
        response = client.put(detail_url(cat.pk), {"name": "Office"})
        assert response.status_code == 200
        assert response.data["name"] == "Office"

    def test_cannot_update_other_users_category(self, auth_client, create_user):
        """User cannot update another user's category (404 due to queryset scoping)."""
        client, _ = auth_client
        other = create_user(username="other", email="other@example.com")
        cat = Category.objects.create(name="Other's", owner=other)
        response = client.put(detail_url(cat.pk), {"name": "Hacked"})
        assert response.status_code == 404


@pytest.mark.django_db
class TestCategoryDelete:
    """Test suite for DELETE /api/categories/{id}/."""

    def test_delete_own_category(self, auth_client):
        """Owner can delete their category."""
        client, user = auth_client
        cat = Category.objects.create(name="Work", owner=user)
        response = client.delete(detail_url(cat.pk))
        assert response.status_code == 204
        assert not Category.objects.filter(pk=cat.pk).exists()

    def test_cannot_delete_other_users_category(self, auth_client, create_user):
        """User cannot delete another user's category (404 due to queryset scoping)."""
        client, _ = auth_client
        other = create_user(username="other", email="other@example.com")
        cat = Category.objects.create(name="Other's", owner=other)
        response = client.delete(detail_url(cat.pk))
        assert response.status_code == 404
