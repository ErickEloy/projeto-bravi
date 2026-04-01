"""Tests for task sharing: grant, revoke, and permission enforcement."""

import pytest
from django.urls import reverse

from apps.tasks.models import Task, TaskShare

LIST_URL = reverse("task-list")


def detail_url(task_id):
    return reverse("task-detail", kwargs={"pk": task_id})


def share_url(task_id):
    return reverse("task-share", kwargs={"pk": task_id})


def unshare_url(task_id, user_id):
    return reverse("task-unshare", kwargs={"pk": task_id, "user_id": user_id})


def shares_url(task_id):
    return reverse("task-shares", kwargs={"pk": task_id})


@pytest.mark.django_db
class TestShareTask:
    """Test suite for POST /api/tasks/{id}/share/."""

    def test_owner_shares_task(self, auth_client, create_user):
        """Owner can share a task with another user."""
        client, owner = auth_client
        other = create_user(username="other", email="other@example.com")
        task = Task.objects.create(title="Shared task", owner=owner)

        response = client.post(share_url(task.pk), {
            "shared_with": other.pk,
            "permission": "view",
        })
        assert response.status_code == 201
        assert TaskShare.objects.filter(task=task, shared_with=other).exists()

    def test_duplicate_share(self, auth_client, create_user):
        """Sharing with the same user twice returns 400."""
        client, owner = auth_client
        other = create_user(username="other", email="other@example.com")
        task = Task.objects.create(title="Task", owner=owner)
        TaskShare.objects.create(task=task, shared_with=other, permission="view")

        response = client.post(share_url(task.pk), {
            "shared_with": other.pk,
            "permission": "edit",
        })
        assert response.status_code == 400

    def test_cannot_share_with_self(self, auth_client):
        """Owner cannot share a task with themselves."""
        client, owner = auth_client
        task = Task.objects.create(title="Task", owner=owner)

        response = client.post(share_url(task.pk), {
            "shared_with": owner.pk,
            "permission": "view",
        })
        assert response.status_code == 400

    def test_non_owner_cannot_share(self, api_client, create_user):
        """Non-owner cannot share a task."""
        owner = create_user(username="owner", email="owner@example.com")
        other = create_user(username="other", email="other@example.com")
        third = create_user(username="third", email="third@example.com")
        task = Task.objects.create(title="Task", owner=owner)
        TaskShare.objects.create(task=task, shared_with=other, permission="edit")

        api_client.force_authenticate(user=other)
        response = api_client.post(share_url(task.pk), {
            "shared_with": third.pk,
            "permission": "view",
        })
        assert response.status_code == 403


@pytest.mark.django_db
class TestUnshareTask:
    """Test suite for DELETE /api/tasks/{id}/unshare/{user_id}/."""

    def test_owner_revokes_share(self, auth_client, create_user):
        """Owner can revoke a share."""
        client, owner = auth_client
        other = create_user(username="other", email="other@example.com")
        task = Task.objects.create(title="Task", owner=owner)
        TaskShare.objects.create(task=task, shared_with=other, permission="view")

        response = client.delete(unshare_url(task.pk, other.pk))
        assert response.status_code == 204
        assert not TaskShare.objects.filter(task=task, shared_with=other).exists()


@pytest.mark.django_db
class TestListShares:
    """Test suite for GET /api/tasks/{id}/shares/."""

    def test_owner_lists_shares(self, auth_client, create_user):
        """Owner can list all shares for a task."""
        client, owner = auth_client
        other = create_user(username="other", email="other@example.com")
        task = Task.objects.create(title="Task", owner=owner)
        TaskShare.objects.create(task=task, shared_with=other, permission="view")

        response = client.get(shares_url(task.pk))
        assert response.status_code == 200
        assert len(response.data) == 1
        assert response.data[0]["shared_with_username"] == "other"


@pytest.mark.django_db
class TestSharedPermissions:
    """Test permission enforcement for shared tasks."""

    def test_view_shared_user_can_read(self, api_client, create_user):
        """User with 'view' share can read the task."""
        owner = create_user(username="owner", email="owner@example.com")
        viewer = create_user(username="viewer", email="viewer@example.com")
        task = Task.objects.create(title="Shared task", owner=owner)
        TaskShare.objects.create(task=task, shared_with=viewer, permission="view")

        api_client.force_authenticate(user=viewer)
        response = api_client.get(detail_url(task.pk))
        assert response.status_code == 200

    def test_view_shared_user_cannot_write(self, api_client, create_user):
        """User with 'view' share cannot update the task."""
        owner = create_user(username="owner", email="owner@example.com")
        viewer = create_user(username="viewer", email="viewer@example.com")
        task = Task.objects.create(title="Task", owner=owner)
        TaskShare.objects.create(task=task, shared_with=viewer, permission="view")

        api_client.force_authenticate(user=viewer)
        response = api_client.patch(detail_url(task.pk), {"title": "Hacked"})
        assert response.status_code == 403

    def test_edit_shared_user_can_write(self, api_client, create_user):
        """User with 'edit' share can update the task."""
        owner = create_user(username="owner", email="owner@example.com")
        editor = create_user(username="editor", email="editor@example.com")
        task = Task.objects.create(title="Task", owner=owner)
        TaskShare.objects.create(task=task, shared_with=editor, permission="edit")

        api_client.force_authenticate(user=editor)
        response = api_client.patch(detail_url(task.pk), {"title": "Updated"})
        assert response.status_code == 200
        assert response.data["title"] == "Updated"

    def test_shared_user_cannot_delete(self, api_client, create_user):
        """Even a user with 'edit' share cannot delete the task."""
        owner = create_user(username="owner", email="owner@example.com")
        editor = create_user(username="editor", email="editor@example.com")
        task = Task.objects.create(title="Task", owner=owner)
        TaskShare.objects.create(task=task, shared_with=editor, permission="edit")

        api_client.force_authenticate(user=editor)
        response = api_client.delete(detail_url(task.pk))
        assert response.status_code == 403

    def test_shared_task_appears_in_list(self, api_client, create_user):
        """Shared tasks appear in the recipient's task list."""
        owner = create_user(username="owner", email="owner@example.com")
        viewer = create_user(username="viewer", email="viewer@example.com")
        task = Task.objects.create(title="Shared task", owner=owner)
        TaskShare.objects.create(task=task, shared_with=viewer, permission="view")

        api_client.force_authenticate(user=viewer)
        response = api_client.get(LIST_URL)
        assert response.data["count"] == 1
        assert response.data["results"][0]["title"] == "Shared task"
