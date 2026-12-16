from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from profiles_app.models import Profile
from .list_serializers import (
    BusinessProfileSerializer,
    CustomerProfileSerializer,
)
from .permissions import IsProfileOwnerOrReadOnly
from .serializers import ProfileSerializer


class ProfileDetailView(generics.RetrieveUpdateAPIView):
    """Retrieve a profile or update an owned profile."""

    queryset = Profile.objects.select_related("user")
    serializer_class = ProfileSerializer
    permission_classes = [
        IsAuthenticated,
        IsProfileOwnerOrReadOnly,
    ]
    lookup_field = "user_id"
    http_method_names = ["get", "patch", "head", "options"]


class BusinessProfileListView(generics.ListAPIView):
    """List all business profiles."""

    queryset = Profile.objects.select_related("user").filter(
        user__type="business",
    ).order_by("user_id")
    serializer_class = BusinessProfileSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None


class CustomerProfileListView(generics.ListAPIView):
    """List all customer profiles."""

    queryset = Profile.objects.select_related("user").filter(
        user__type="customer",
    ).order_by("user_id")
    serializer_class = CustomerProfileSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None
