from rest_framework import serializers

from .serializers import ProfileSerializer


class BusinessProfileSerializer(ProfileSerializer):
    """Serialize business profiles for the profile list."""

    class Meta(ProfileSerializer.Meta):
        fields = [
            "user",
            "username",
            "first_name",
            "last_name",
            "file",
            "location",
            "tel",
            "description",
            "working_hours",
            "type",
        ]


class CustomerProfileSerializer(ProfileSerializer):
    """Serialize customer profiles for the profile list."""

    uploaded_at = serializers.DateTimeField(
        source="created_at",
        read_only=True,
    )

    class Meta(ProfileSerializer.Meta):
        fields = [
            "user",
            "username",
            "first_name",
            "last_name",
            "file",
            "uploaded_at",
            "type",
        ]
