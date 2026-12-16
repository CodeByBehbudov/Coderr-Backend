from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework import serializers
from rest_framework.reverse import reverse

from offers_app.models import Offer, OfferDetail


User = get_user_model()


class OfferDetailSerializer(serializers.ModelSerializer):
    """Serialize and validate individual offer packages."""

    price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=Decimal("0.00"),
    )

    features = serializers.ListField(
        child=serializers.CharField(),
    )

    class Meta:
        model = OfferDetail
        fields = [
            "id",
            "title",
            "revisions",
            "delivery_time_in_days",
            "price",
            "features",
            "offer_type",
        ]
        read_only_fields = ["id"]


class OfferDetailLinkSerializer(serializers.ModelSerializer):
    """Provide an ID and API link for an offer package."""

    url = serializers.SerializerMethodField()

    class Meta:
        model = OfferDetail
        fields = [
            "id",
            "url",
        ]

    def get_url(self, obj):
        """Return the API URL of the package."""
        request = self.context.get("request")

        return reverse(
            "offerdetail-detail",
            args=[obj.id],
            request=request,
        )


class OfferUserDetailsSerializer(serializers.ModelSerializer):
    """Provide public information about an offer owner."""

    class Meta:
        model = User
        fields = [
            "first_name",
            "last_name",
            "username",
        ]


class OfferListSerializer(serializers.ModelSerializer):
    """Serialize offers for the public offer list."""

    details = OfferDetailLinkSerializer(
        many=True,
        read_only=True,
    )
    min_price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        read_only=True,
    )
    min_delivery_time = serializers.IntegerField(
        read_only=True,
    )
    user_details = OfferUserDetailsSerializer(
        source="user",
        read_only=True,
    )

    class Meta:
        model = Offer
        fields = [
            "id",
            "user",
            "title",
            "image",
            "description",
            "created_at",
            "updated_at",
            "details",
            "min_price",
            "min_delivery_time",
            "user_details",
        ]


class OfferSerializer(serializers.ModelSerializer):
    """Serialize offers with their three packages."""

    details = OfferDetailSerializer(
        many=True,
        required=False,
    )

    class Meta:
        model = Offer
        fields = [
            "id",
            "user",
            "title",
            "image",
            "description",
            "created_at",
            "updated_at",
            "details",
        ]
        read_only_fields = [
            "id",
            "user",
            "created_at",
            "updated_at",
        ]

    def validate_details(self, value):
        """Ensure all three package types are provided."""
        required_types = {
            "basic",
            "standard",
            "premium",
        }
        provided_types = {
            detail.get("offer_type")
            for detail in value
        }

        if len(value) != 3 or provided_types != required_types:
            raise serializers.ValidationError(
                "An offer must contain exactly one basic, "
                "standard and premium package."
            )

        return value

    def validate(self, attrs):
        """Require packages when creating a new offer."""
        if self.instance is None and "details" not in attrs:
            raise serializers.ValidationError(
                {
                    "details": (
                        "Three offer packages are required."
                    )
                }
            )

        return attrs

    @transaction.atomic
    def create(self, validated_data):
        """Create an offer and its three packages."""
        details_data = validated_data.pop("details")
        offer = Offer.objects.create(**validated_data)

        for detail_data in details_data:
            OfferDetail.objects.create(
                offer=offer,
                **detail_data,
            )

        return offer

    @transaction.atomic
    def update(self, instance, validated_data):
        """Update an offer and optionally its packages."""
        details_data = validated_data.pop(
            "details",
            None,
        )

        for attribute, value in validated_data.items():
            setattr(instance, attribute, value)

        instance.save()

        if details_data is not None:
            existing_details = {
                detail.offer_type: detail
                for detail in instance.details.all()
            }

            for detail_data in details_data:
                offer_type = detail_data["offer_type"]
                detail = existing_details[offer_type]

                for attribute, value in detail_data.items():
                    setattr(detail, attribute, value)

                detail.save()

        return instance