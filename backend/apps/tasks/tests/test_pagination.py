"""Tests for task pagination."""

import pytest
from django.urls import reverse

from apps.tasks.models import Task

LIST_URL = reverse("task-list")


@pytest.mark.django_db
class TestTaskPagination:
    """Test suite for pagination on GET /api/tasks/."""

    def test_default_page_size(self, auth_client):
        """Default page size is 10."""
        client, user = auth_client
        for i in range(15):
            Task.objects.create(title=f"Task {i}", owner=user)

        response = client.get(LIST_URL)
        assert response.status_code == 200
        assert response.data["count"] == 15
        assert len(response.data["results"]) == 10

    def test_second_page(self, auth_client):
        """Page 2 returns remaining tasks."""
        client, user = auth_client
        for i in range(15):
            Task.objects.create(title=f"Task {i}", owner=user)

        response = client.get(LIST_URL, {"page": 2})
        assert response.status_code == 200
        assert len(response.data["results"]) == 5

    def test_out_of_range_page(self, auth_client):
        """Out-of-range page returns 404."""
        client, user = auth_client
        Task.objects.create(title="Only task", owner=user)

        response = client.get(LIST_URL, {"page": 999})
        assert response.status_code == 404
