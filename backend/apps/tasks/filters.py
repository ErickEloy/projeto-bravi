import django_filters

from .models import Task


class TaskFilter(django_filters.FilterSet):
    """
    FilterSet for Task list endpoint.

    Supports filtering by completion status, priority, and category.
    Text search is handled by DRF's SearchFilter (configured on the ViewSet).
    """

    class Meta:
        model = Task
        fields = {
            "is_completed": ["exact"],
            "priority": ["exact"],
            "category": ["exact"],
        }
