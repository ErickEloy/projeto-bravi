from django.conf import settings
from django.db import models


class Task(models.Model):
    """
    A to-do task owned by a user.

    Tasks have a title, optional description, priority level,
    optional due date, and an optional category for organization.
    """

    class Priority(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    is_completed = models.BooleanField(default=False)
    priority = models.CharField(
        max_length=6, choices=Priority.choices, default=Priority.MEDIUM
    )
    due_date = models.DateField(null=True, blank=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="tasks",
    )
    category = models.ForeignKey(
        "categories.Category",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="tasks",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class TaskShare(models.Model):
    """
    Represents a sharing relationship between a task and a user.

    The owner of a task can share it with other users, granting
    either 'view' (read-only) or 'edit' (read-write) permission.
    """

    class Permission(models.TextChoices):
        VIEW = "view", "View"
        EDIT = "edit", "Edit"

    task = models.ForeignKey(
        Task, on_delete=models.CASCADE, related_name="shares"
    )
    shared_with = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="shared_tasks",
    )
    permission = models.CharField(
        max_length=4, choices=Permission.choices, default=Permission.VIEW
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("task", "shared_with")

    def __str__(self):
        return f"{self.task.title} → {self.shared_with.username} ({self.permission})"
