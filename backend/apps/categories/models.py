from django.conf import settings
from django.db import models


class Category(models.Model):
    """
    A user-owned category for organizing tasks.

    Each user can create categories with unique names.
    Categories are private — only the owner can see and manage them.
    """

    name = models.CharField(max_length=100)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="categories",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("name", "owner")
        ordering = ["name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return f"{self.name} ({self.owner.username})"
