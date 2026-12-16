from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework import serializers

from profiles_app.models import Profile


User = get_user_model()


class ProfileSerializer(serializers.ModelSerializer):
    """Serialize and update Coderr user profiles."""

    user = serializers.IntegerField(
        source="user_id",
        read_only=True,
    )
    username = serializers.CharField(
        source="user.username",
        read_only=True,
    )
    first_name = serializers.CharField(
        source="user.first_name",
        max_length=150,
        allow_blank=True,
        required=False,
    )
    last_name = serializers.CharField(
        source="user.last_name",
        max_length=150,
        allow_blank=True,
        required=False,
    )
    email = serializers.EmailField(
        source="user.email",
        max_length=254,
        required=False,
    )
    type = serializers.CharField(
        source="user.type",
        read_only=True,
    )

    class Meta:
        model = Profile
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
            "email",
            "created_at",
        ]
        read_only_fields = ["created_at"]

    def validate_email(self, value):
        """Reject email addresses used by other users."""
        users = User.objects.filter(email__iexact=value)
        if self.instance is not None:
            users = users.exclude(pk=self.instance.user_id)
        if users.exists():
            raise serializers.ValidationError(
                "Email already exists."
            )
        return value

    @transaction.atomic
    def update(self, instance, validated_data):
        """Update user and profile information atomically."""
        user_data = validated_data.pop("user", {})
        user = instance.user
        for field, value in user_data.items():
            setattr(user, field, value)
        if user_data:
            user.save(update_fields=list(user_data))
        return super().update(instance, validated_data)
