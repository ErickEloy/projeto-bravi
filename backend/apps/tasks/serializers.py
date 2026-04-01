from rest_framework import serializers

from apps.categories.serializers import CategorySerializer
from .models import Task, TaskShare


class TaskSerializer(serializers.ModelSerializer):
    """
    Serializer for Task CRUD operations.

    - owner is read-only (auto-set from request.user)
    - category is accepted as an ID on write, returned as nested object on read
    - is_owner indicates if the requesting user owns this task
    - shared_permission returns the share permission level (view/edit) or null
    """

    owner = serializers.ReadOnlyField(source="owner.username")
    category_detail = CategorySerializer(source="category", read_only=True)
    is_owner = serializers.SerializerMethodField()
    shared_permission = serializers.SerializerMethodField()

    class Meta:
        model = Task
        fields = (
            "id",
            "title",
            "description",
            "is_completed",
            "priority",
            "due_date",
            "owner",
            "category",
            "category_detail",
            "is_owner",
            "shared_permission",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "owner", "created_at", "updated_at")

    def get_is_owner(self, obj):
        request = self.context.get("request")
        if request and request.user:
            return obj.owner == request.user
        return False

    def get_shared_permission(self, obj):
        request = self.context.get("request")
        if not request or not request.user or obj.owner == request.user:
            return None
        share = TaskShare.objects.filter(
            task=obj, shared_with=request.user
        ).values_list("permission", flat=True).first()
        return share


class TaskShareSerializer(serializers.ModelSerializer):
    """
    Serializer for creating and listing task shares.

    - shared_with is accepted as a user ID
    - shared_with_username is returned for display
    """

    shared_with_username = serializers.ReadOnlyField(source="shared_with.username")

    class Meta:
        model = TaskShare
        fields = ("id", "shared_with", "shared_with_username", "permission", "created_at")
        read_only_fields = ("id", "created_at")
