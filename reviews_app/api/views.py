from rest_framework import generics
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated

from reviews_app.api.permissions import (
    IsCustomerUser,
    IsReviewAuthor,
)
from reviews_app.api.serializers import (
    ReviewSerializer,
    ReviewUpdateSerializer,
)
from reviews_app.models import Review


class ReviewListCreateView(generics.ListCreateAPIView):
    """List reviews or create a customer review."""

    queryset = (
        Review.objects
        .select_related(
            "business_user",
            "reviewer",
        )
        .order_by("-updated_at")
    )
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        """Allow only customers to create reviews."""
        if self.request.method == "POST":
            permission_classes = [IsCustomerUser]
        else:
            permission_classes = [IsAuthenticated]

        return [
            permission()
            for permission in permission_classes
        ]

    def get_queryset(self):
        """Filter and order reviews."""
        queryset = super().get_queryset()
        parameters = self.request.query_params

        business_user_id = parameters.get(
            "business_user_id"
        )
        if business_user_id:
            try:
                business_user_id = int(
                    business_user_id
                )
            except ValueError as error:
                raise ValidationError(
                    {
                        "business_user_id": (
                            "Business user ID must "
                            "be an integer."
                        )
                    }
                ) from error

            queryset = queryset.filter(
                business_user_id=business_user_id,
            )

        reviewer_id = parameters.get("reviewer_id")
        if reviewer_id:
            try:
                reviewer_id = int(reviewer_id)
            except ValueError as error:
                raise ValidationError(
                    {
                        "reviewer_id": (
                            "Reviewer ID must be an integer."
                        )
                    }
                ) from error

            queryset = queryset.filter(
                reviewer_id=reviewer_id,
            )

        ordering = parameters.get("ordering")
        allowed_ordering = {
            "updated_at",
            "-updated_at",
            "rating",
            "-rating",
        }

        if ordering in allowed_ordering:
            queryset = queryset.order_by(
                ordering,
                "-id",
            )

        return queryset

    def perform_create(self, serializer):
        """Assign the authenticated customer as reviewer."""
        serializer.save(
            reviewer=self.request.user,
        )


class ReviewUpdateDeleteView(
    generics.RetrieveUpdateDestroyAPIView
):
    """Update or delete a review."""

    queryset = Review.objects.select_related(
        "business_user",
        "reviewer",
    )
    serializer_class = ReviewUpdateSerializer
    permission_classes = [
        IsAuthenticated,
        IsReviewAuthor,
    ]
    http_method_names = [
        "patch",
        "delete",
        "options",
    ]