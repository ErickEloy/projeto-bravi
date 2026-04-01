from rest_framework import serializers

from .models import Category


class CategorySerializer(serializers.ModelSerializer):
    """
    Serializer for Category CRUD.

    The owner is set automatically from the request user and
    excluded from input. Validates name uniqueness per owner.
    """

    class Meta:
        model = Category
        fields = ("id", "name", "created_at")
        read_only_fields = ("id", "created_at")

    def validate_name(self, value):
        """Ensure category name is unique for this owner."""
        request = self.context["request"]
        queryset = Category.objects.filter(name=value, owner=request.user)

        # On update, exclude the current instance
        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)

        if queryset.exists():
            raise serializers.ValidationError(
                "You already have a category with this name."
            )
        return value
