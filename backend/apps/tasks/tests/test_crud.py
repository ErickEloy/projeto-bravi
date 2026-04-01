"""Tests for Task CRUD operations (owner-only, no sharing yet)."""

import pytest
from django.urls import reverse

from apps.tasks.models import Task

LIST_URL = reverse("task-list")


def detail_url(task_id):
    return reverse("task-detail", kwargs={"pk": task_id})


@pytest.mark.django_db
class TestTaskCreate:
    """Test suite for POST /api/tasks/."""

    def test_create_task(self, auth_client):
        """Authenticated user can create a task."""
        client, user = auth_client
        data = {
            "title": "Buy groceries",
            "description": "Milk, eggs, bread",
            "priority": "high",
        }
        response = client.post(LIST_URL, data)
        assert response.status_code == 201
        assert response.data["title"] == "Buy groceries"
        assert response.data["owner"] == user.username
        assert response.data["is_completed"] is False

    def test_create_task_minimal(self, auth_client):
        """Task can be created with just a title."""
        client, _ = auth_client
        response = client.post(LIST_URL, {"title": "Minimal task"})
        assert response.status_code == 201
        assert response.data["priority"] == "medium"  # default

    def test_create_task_unauthenticated(self, api_client):
        """Unauthenticated request returns 401."""
        response = api_client.post(LIST_URL, {"title": "Test"})
        assert response.status_code == 401


@pytest.mark.django_db
class TestTaskList:
    """Test suite for GET /api/tasks/."""

    def test_list_own_tasks(self, auth_client):
        """User sees their own tasks."""
        client, user = auth_client
        Task.objects.create(title="Task 1", owner=user)
        Task.objects.create(title="Task 2", owner=user)
        response = client.get(LIST_URL)
        assert response.status_code == 200
        assert response.data["count"] == 2

    def test_cannot_see_other_users_tasks(self, auth_client, create_user):
        """User cannot see tasks owned by other users (unless shared)."""
        client, user = auth_client
        other = create_user(username="other", email="other@example.com")
        Task.objects.create(title="My task", owner=user)
        Task.objects.create(title="Other's task", owner=other)
        response = client.get(LIST_URL)
        assert response.data["count"] == 1
        assert response.data["results"][0]["title"] == "My task"


@pytest.mark.django_db
class TestTaskRetrieve:
    """Test suite for GET /api/tasks/{id}/."""

    def test_retrieve_own_task(self, auth_client):
        """Owner can retrieve their task."""
        client, user = auth_client
        task = Task.objects.create(title="My task", owner=user)
        response = client.get(detail_url(task.pk))
        assert response.status_code == 200
        assert response.data["title"] == "My task"

    def test_cannot_retrieve_other_users_task(self, auth_client, create_user):
        """User cannot retrieve another user's unshared task."""
        client, _ = auth_client
        other = create_user(username="other", email="other@example.com")
        task = Task.objects.create(title="Other's task", owner=other)
        response = client.get(detail_url(task.pk))
        assert response.status_code == 404


@pytest.mark.django_db
class TestTaskUpdate:
    """Test suite for PUT/PATCH /api/tasks/{id}/."""

    def test_update_own_task(self, auth_client):
        """Owner can update their task."""
        client, user = auth_client
        task = Task.objects.create(title="Old title", owner=user)
        response = client.put(
            detail_url(task.pk),
            {"title": "New title", "priority": "high"},
        )
        assert response.status_code == 200
        assert response.data["title"] == "New title"

    def test_toggle_complete(self, auth_client):
        """Owner can toggle task completion via PATCH."""
        client, user = auth_client
        task = Task.objects.create(title="Task", owner=user, is_completed=False)
        response = client.patch(detail_url(task.pk), {"is_completed": True})
        assert response.status_code == 200
        assert response.data["is_completed"] is True

    def test_cannot_update_other_users_task(self, auth_client, create_user):
        """User cannot update another user's unshared task."""
        client, _ = auth_client
        other = create_user(username="other", email="other@example.com")
        task = Task.objects.create(title="Other's task", owner=other)
        response = client.put(
            detail_url(task.pk), {"title": "Hacked"}
        )
        assert response.status_code == 404


@pytest.mark.django_db
class TestTaskDelete:
    """Test suite for DELETE /api/tasks/{id}/."""

    def test_delete_own_task(self, auth_client):
        """Owner can delete their task."""
        client, user = auth_client
        task = Task.objects.create(title="Delete me", owner=user)
        response = client.delete(detail_url(task.pk))
        assert response.status_code == 204
        assert not Task.objects.filter(pk=task.pk).exists()

    def test_cannot_delete_other_users_task(self, auth_client, create_user):
        """User cannot delete another user's task."""
        client, _ = auth_client
        other = create_user(username="other", email="other@example.com")
        task = Task.objects.create(title="Other's task", owner=other)
        response = client.delete(detail_url(task.pk))
        assert response.status_code == 404
