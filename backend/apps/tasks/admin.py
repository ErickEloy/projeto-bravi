from django.contrib import admin

from .models import Task, TaskShare


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "owner", "priority", "is_completed", "due_date", "category", "created_at")
    list_filter = ("is_completed", "priority", "owner")
    search_fields = ("title", "description")


@admin.register(TaskShare)
class TaskShareAdmin(admin.ModelAdmin):
    list_display = ("task", "shared_with", "permission", "created_at")
    list_filter = ("permission",)
