from rest_framework.permissions import BasePermission


class IsCustomerUser(BasePermission):
    """Allow only authenticated customer users."""

    message = "Only customer users can create reviews."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.type == "customer"
        )


class IsReviewAuthor(BasePermission):
    """Allow changes only by the review author."""

    message = "Only the review author can change it."

    def has_object_permission(
        self,
        request,
        view,
        obj,
    ):
        return obj.reviewer == request.user