from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsProfileOwnerOrReadOnly(BasePermission):
    """Allow users to modify only their own profile."""

    def has_object_permission(self, request, view, obj):
        """Check read access and profile ownership."""
        if request.method in SAFE_METHODS:
            return True
        return obj.user_id == request.user.id