from rest_framework import serializers

from reviews_app.models import Review


class ReviewSerializer(serializers.ModelSerializer):
    """Serialize and validate customer reviews."""

    class Meta:
        model = Review
        fields = [
            "id",
            "business_user",
            "reviewer",
            "rating",
            "description",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "reviewer",
            "created_at",
            "updated_at",
        ]

    def validate_business_user(self, value):
        """Require a business user as review target."""
        if value.type != "business":
            raise serializers.ValidationError(
                "Reviews can only target business users."
            )

        return value

    def validate(self, attrs):
        """Prevent duplicate customer reviews."""
        request = self.context.get("request")

        if request and self.instance is None:
            business_user = attrs.get("business_user")
            duplicate_exists = Review.objects.filter(
                business_user=business_user,
                reviewer=request.user,
            ).exists()

            if duplicate_exists:
                raise serializers.ValidationError(
                    "You have already reviewed "
                    "this business user."
                )

        return attrs


class ReviewUpdateSerializer(serializers.ModelSerializer):
    """Update only rating and description."""

    class Meta:
        model = Review
        fields = [
            "rating",
            "description",
        ]

    def to_representation(self, instance):
        """Return the complete updated review."""
        return ReviewSerializer(
            instance,
            context=self.context,
        ).data