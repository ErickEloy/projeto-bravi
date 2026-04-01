"""
URL configuration for the Advanced To-Do List project.

API endpoints are mounted under /api/ and added incrementally
as each app is implemented.
"""

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    # API routes
    path("api/auth/", include("apps.users.urls")),
    path("api/", include("apps.categories.urls")),
    path("api/", include("apps.tasks.urls")),
    path("api/", include("apps.integrations.urls")),
]
