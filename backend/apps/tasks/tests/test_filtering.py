"""Tests for task filtering."""

import pytest
from django.urls import reverse

from apps.tasks.models import Task
from apps.categories.models import Category

LIST_URL = reverse("task-list")


@pytest.mark.django_db
class TestTaskFiltering:
    """Test suite for query parameter filtering on GET /api/tasks/."""

    def test_filter_by_completed(self, auth_client):
        """Filter tasks by is_completed."""
        client, user = auth_client
        Task.objects.create(title="Done", owner=user, is_completed=True)
        Task.objects.create(title="Not done", owner=user, is_completed=False)

        response = client.get(LIST_URL, {"is_completed": "true"})
        assert response.data["count"] == 1
        assert response.data["results"][0]["title"] == "Done"

    def test_filter_by_priority(self, auth_client):
        """Filter tasks by priority."""
        client, user = auth_client
        Task.objects.create(title="High", owner=user, priority="high")
        Task.objects.create(title="Low", owner=user, priority="low")

        response = client.get(LIST_URL, {"priority": "high"})
        assert response.data["count"] == 1
        assert response.data["results"][0]["title"] == "High"

    def test_filter_by_category(self, auth_client):
        """Filter tasks by category ID."""
        client, user = auth_client
        cat = Category.objects.create(name="Work", owner=user)
        Task.objects.create(title="Work task", owner=user, category=cat)
        Task.objects.create(title="No category", owner=user)

        response = client.get(LIST_URL, {"category": cat.pk})
        assert response.data["count"] == 1
        assert response.data["results"][0]["title"] == "Work task"

    def test_search_by_title(self, auth_client):
        """Search filter on title."""
        client, user = auth_client
        Task.objects.create(title="Buy groceries", owner=user)
        Task.objects.create(title="Read a book", owner=user)

        response = client.get(LIST_URL, {"search": "groceries"})
        assert response.data["count"] == 1
        assert response.data["results"][0]["title"] == "Buy groceries"

    def test_search_by_description(self, auth_client):
        """Search filter on description."""
        client, user = auth_client
        Task.objects.create(title="Task", description="milk and eggs", owner=user)
        Task.objects.create(title="Other", description="nothing here", owner=user)

        response = client.get(LIST_URL, {"search": "milk"})
        assert response.data["count"] == 1

    def test_combined_filters(self, auth_client):
        """Multiple filters work together."""
        client, user = auth_client
        Task.objects.create(title="High done", owner=user, priority="high", is_completed=True)
        Task.objects.create(title="High pending", owner=user, priority="high", is_completed=False)
        Task.objects.create(title="Low done", owner=user, priority="low", is_completed=True)

        response = client.get(LIST_URL, {"priority": "high", "is_completed": "true"})
        assert response.data["count"] == 1
        assert response.data["results"][0]["title"] == "High done"
