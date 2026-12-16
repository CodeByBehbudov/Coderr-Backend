from django.contrib.auth import get_user_model
from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from orders_app.api.permissions import (
    IsAssignedBusinessUser,
    IsCustomerUser,
    IsStaffUser,
)
from orders_app.api.serializers import (
    OrderCreateSerializer,
    OrderSerializer,
    OrderStatusSerializer,
)
from orders_app.models import Order


User = get_user_model()


class OrderListCreateView(generics.ListCreateAPIView):
    """List the user's orders or create a new order."""

    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Return only orders involving the current user."""
        user = self.request.user

        return (
            Order.objects
            .filter(
                Q(customer_user=user)
                | Q(business_user=user)
            )
            .select_related(
                "customer_user",
                "business_user",
            )
            .order_by("-created_at")
        )

    def get_serializer_class(self):
        """Select the serializer based on the request method."""
        if self.request.method == "POST":
            return OrderCreateSerializer

        return OrderSerializer

    def get_permissions(self):
        """Allow only customers to create orders."""
        if self.request.method == "POST":
            permission_classes = [IsCustomerUser]
        else:
            permission_classes = [IsAuthenticated]

        return [
            permission()
            for permission in permission_classes
        ]


class OrderStatusUpdateDeleteView(
    generics.RetrieveUpdateDestroyAPIView
):
    """Update an order status or delete an order."""

    queryset = (
        Order.objects
        .select_related(
            "customer_user",
            "business_user",
        )
        .all()
    )
    serializer_class = OrderStatusSerializer
    http_method_names = [
        "patch",
        "delete",
        "options",
    ]
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        """Apply method-specific order permissions."""
        if self.request.method == "PATCH":
            permission_classes = [
                IsAuthenticated,
                IsAssignedBusinessUser,
            ]
        elif self.request.method == "DELETE":
            permission_classes = [
                IsAuthenticated,
                IsStaffUser,
            ]
        else:
            permission_classes = [IsAuthenticated]

        return [
            permission()
            for permission in permission_classes
        ]


class OrderCountView(APIView):
    """Return the number of active business orders."""

    permission_classes = [IsAuthenticated]

    def get(self, request, business_user_id):
        """Count orders with in-progress status."""
        business_user = get_object_or_404(
            User,
            id=business_user_id,
            type="business",
        )

        order_count = Order.objects.filter(
            business_user=business_user,
            status=Order.Status.IN_PROGRESS,
        ).count()

        return Response(
            {
                "order_count": order_count,
            }
        )


class CompletedOrderCountView(APIView):
    """Return the number of completed business orders."""

    permission_classes = [IsAuthenticated]

    def get(self, request, business_user_id):
        """Count orders with completed status."""
        business_user = get_object_or_404(
            User,
            id=business_user_id,
            type="business",
        )

        completed_order_count = Order.objects.filter(
            business_user=business_user,
            status=Order.Status.COMPLETED,
        ).count()

        return Response(
            {
                "completed_order_count": (
                    completed_order_count
                ),
            }
        )