from rest_framework import permissions

from .models import TaskShare


class IsTaskOwner(permissions.BasePermission):
    """
    Full access for the task owner only.
    Used for destructive actions (delete) and management actions (share/unshare).
    """

    def has_object_permission(self, request, view, obj):
        return obj.owner == request.user


class IsTaskOwnerOrSharedView(permissions.BasePermission):
    """
    Read access for the task owner or anyone the task is shared with
    (regardless of view or edit permission level).
    """

    def has_object_permission(self, request, view, obj):
        if obj.owner == request.user:
            return True
        return TaskShare.objects.filter(
            task=obj, shared_with=request.user
        ).exists()


class IsTaskOwnerOrSharedEdit(permissions.BasePermission):
    """
    Write access for the task owner or anyone the task is shared with
    who has 'edit' permission.
    """

    def has_object_permission(self, request, view, obj):
        if obj.owner == request.user:
            return True
        return TaskShare.objects.filter(
            task=obj, shared_with=request.user, permission=TaskShare.Permission.EDIT
        ).exists()
