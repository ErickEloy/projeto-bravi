from django.db.models import Q
import django_filters
from rest_framework import viewsets, permissions, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Task, TaskShare
from .serializers import TaskSerializer, TaskShareSerializer
from .permissions import IsTaskOwner, IsTaskOwnerOrSharedView, IsTaskOwnerOrSharedEdit
from .filters import TaskFilter
from .pagination import TaskPagination


class TaskViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Task CRUD with sharing support.

    Queryset returns tasks the user owns OR tasks shared with them.
    Permissions vary by action — see get_permissions().
    """

    serializer_class = TaskSerializer
    filterset_class = TaskFilter
    pagination_class = TaskPagination
    filter_backends = [
        django_filters.rest_framework.DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    search_fields = ["title", "description"]
    ordering_fields = ["created_at", "priority", "due_date"]

    def get_queryset(self):
        user = self.request.user
        shared_only = self.request.query_params.get("shared_only", "").lower()
        owned_only = self.request.query_params.get("owned_only", "").lower()

        if shared_only in ("true", "1"):
            return Task.objects.filter(
                shares__shared_with=user
            ).distinct().select_related("owner", "category")

        if owned_only in ("true", "1"):
            return Task.objects.filter(
                owner=user
            ).select_related("owner", "category")

        owned = Q(owner=user)
        shared = Q(shares__shared_with=user)
        return Task.objects.filter(owned | shared).distinct().select_related(
            "owner", "category"
        )

    def get_permissions(self):
        if self.action in ("list", "create", "stats"):
            return [permissions.IsAuthenticated()]
        elif self.action == "retrieve":
            return [permissions.IsAuthenticated(), IsTaskOwnerOrSharedView()]
        elif self.action in ("update", "partial_update"):
            return [permissions.IsAuthenticated(), IsTaskOwnerOrSharedEdit()]
        else:
            # destroy, share, unshare, shares — owner only
            return [permissions.IsAuthenticated(), IsTaskOwner()]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    # ----- Stats action (accurate aggregation, no pagination cap) -----

    @action(detail=False, methods=["get"], url_path="stats")
    def stats(self, request):
        """Return owned and shared task counts for the dashboard."""
        owned_qs = Task.objects.filter(owner=request.user)
        owned_total = owned_qs.count()
        owned_completed = owned_qs.filter(is_completed=True).count()

        shared_total = Task.objects.filter(
            shares__shared_with=request.user
        ).distinct().count()

        return Response({
            "owned_total": owned_total,
            "owned_completed": owned_completed,
            "owned_pending": owned_total - owned_completed,
            "shared_total": shared_total,
        })

    @action(detail=True, methods=["post"], url_path="share")
    def share(self, request, pk=None):
        """Share this task with another user."""
        task = self.get_object()
        serializer = TaskShareSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        shared_with_id = serializer.validated_data["shared_with"].pk
        if shared_with_id == request.user.pk:
            return Response(
                {"detail": "You cannot share a task with yourself."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if TaskShare.objects.filter(task=task, shared_with_id=shared_with_id).exists():
            return Response(
                {"detail": "Task is already shared with this user."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer.save(task=task)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(
        detail=True,
        methods=["delete"],
        url_path=r"unshare/(?P<user_id>\d+)",
        url_name="unshare",
    )
    def unshare(self, request, pk=None, user_id=None):
        """Revoke a task share for a specific user."""
        task = self.get_object()
        try:
            share = TaskShare.objects.get(task=task, shared_with_id=user_id)
        except TaskShare.DoesNotExist:
            return Response(
                {"detail": "Share not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        share.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["get"], url_path="shares")
    def shares(self, request, pk=None):
        """List all shares for this task."""
        task = self.get_object()
        shares = TaskShare.objects.filter(task=task).select_related("shared_with")
        serializer = TaskShareSerializer(shares, many=True)
        return Response(serializer.data)
