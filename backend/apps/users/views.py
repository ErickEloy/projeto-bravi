from django.contrib.auth.models import User
from rest_framework import generics, permissions, filters

from .serializers import RegisterSerializer, UserSerializer, UserSearchSerializer


class RegisterView(generics.CreateAPIView):
    """Register a new user. Open to unauthenticated requests."""

    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class MeView(generics.RetrieveAPIView):
    """Return the currently authenticated user's profile."""

    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class UserSearchView(generics.ListAPIView):
    """
    Search users by username. Used by the frontend sharing modal
    to find users to share tasks with.
    """

    serializer_class = UserSearchSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = None
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["username"]
    ordering = ["username"]

    def get_queryset(self):
        # Exclude the requesting user from search results
        return User.objects.exclude(pk=self.request.user.pk)
