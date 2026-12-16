from decimal import Decimal, InvalidOperation

from django.db.models import Min, Q
from rest_framework import generics, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, IsAuthenticated

from offers_app.api.permissions import (
    IsBusinessUser,
    IsOfferOwner,
)
from offers_app.api.serializers import (
    OfferDetailSerializer,
    OfferListSerializer,
    OfferSerializer,
)
from offers_app.models import Offer, OfferDetail


class OfferPagination(PageNumberPagination):
    """Paginate the public offer list."""

    page_size = 6
    page_size_query_param = "page_size"
    max_page_size = 100


class OfferViewSet(viewsets.ModelViewSet):
    """List, create, retrieve, update and delete offers."""

    queryset = (
        Offer.objects
        .select_related("user")
        .prefetch_related("details")
        .annotate(
            min_price=Min("details__price"),
            min_delivery_time=Min(
                "details__delivery_time_in_days"
            ),
        )
        .order_by("-id")
    )
    serializer_class = OfferSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = OfferPagination

    def get_serializer_class(self):
        """Use a specialized serializer for the offer list."""
        if self.action == "list":
            return OfferListSerializer

        return OfferSerializer

    def get_permissions(self):
        """Return permissions based on the requested action."""
        if self.action == "list":
            permission_classes = [AllowAny]
        elif self.action == "create":
            permission_classes = [IsBusinessUser]
        elif self.action in [
            "update",
            "partial_update",
            "destroy",
        ]:
            permission_classes = [
                IsAuthenticated,
                IsOfferOwner,
            ]
        else:
            permission_classes = [IsAuthenticated]

        return [
            permission()
            for permission in permission_classes
        ]

    def get_queryset(self):
        """Filter, search and order the offer list."""
        queryset = super().get_queryset()
        parameters = self.request.query_params

        creator_id = parameters.get("creator_id")
        if creator_id:
            try:
                creator_id = int(creator_id)
            except ValueError as error:
                raise ValidationError(
                    {
                        "creator_id": (
                            "Creator ID must be an integer."
                        )
                    }
                ) from error

            queryset = queryset.filter(
                user_id=creator_id,
            )

        min_price = parameters.get("min_price")
        if min_price:
            try:
                min_price = Decimal(min_price)
            except InvalidOperation as error:
                raise ValidationError(
                    {
                        "min_price": (
                            "Minimum price must be a number."
                        )
                    }
                ) from error

            queryset = queryset.filter(
                min_price__gte=min_price,
            )

        max_delivery_time = parameters.get(
            "max_delivery_time"
        )
        if max_delivery_time:
            try:
                max_delivery_time = int(
                    max_delivery_time
                )
            except ValueError as error:
                raise ValidationError(
                    {
                        "max_delivery_time": (
                            "Maximum delivery time must "
                            "be an integer."
                        )
                    }
                ) from error

            queryset = queryset.filter(
                min_delivery_time__lte=max_delivery_time,
            )

        search = parameters.get("search")
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search)
                | Q(description__icontains=search)
            )

        ordering = parameters.get("ordering")
        allowed_ordering = {
            "updated_at",
            "-updated_at",
            "min_price",
            "-min_price",
        }

        if ordering in allowed_ordering:
            queryset = queryset.order_by(
                ordering,
                "-id",
            )

        return queryset

    def perform_create(self, serializer):
        """Assign the authenticated user to the new offer."""
        serializer.save(user=self.request.user)


class OfferDetailRetrieveView(generics.RetrieveAPIView):
    """Retrieve a single offer package."""

    queryset = OfferDetail.objects.select_related(
        "offer",
        "offer__user",
    )
    serializer_class = OfferDetailSerializer
    permission_classes = [IsAuthenticated]