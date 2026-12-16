from rest_framework.permissions import BasePermission


class IsBusinessUser(BasePermission):
    """Allow only authenticated business users."""

    message = "Only business users can create offers."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.type == "business"
        )


class IsOfferOwner(BasePermission):
    """Allow changes only by the owner of an offer."""

    message = "Only the owner can modify or delete this offer."

    def has_object_permission(self, request, view, obj):
        return obj.user == request.user