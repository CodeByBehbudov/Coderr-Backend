from rest_framework import serializers

from offers_app.models import OfferDetail
from orders_app.models import Order


class OrderSerializer(serializers.ModelSerializer):
    """Serialize complete order information."""

    class Meta:
        model = Order
        fields = [
            "id",
            "customer_user",
            "business_user",
            "title",
            "revisions",
            "delivery_time_in_days",
            "price",
            "features",
            "offer_type",
            "status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class OrderCreateSerializer(serializers.Serializer):
    """Create an order from an offer package."""

    offer_detail_id = serializers.PrimaryKeyRelatedField(
        queryset=OfferDetail.objects.select_related(
            "offer",
            "offer__user",
        ),
        source="offer_detail",
        write_only=True,
    )

    def create(self, validated_data):
        """Copy package data into a new order."""
        offer_detail = validated_data["offer_detail"]
        customer_user = self.context["request"].user

        return Order.objects.create(
            customer_user=customer_user,
            business_user=offer_detail.offer.user,
            title=offer_detail.title,
            revisions=offer_detail.revisions,
            delivery_time_in_days=(
                offer_detail.delivery_time_in_days
            ),
            price=offer_detail.price,
            features=list(offer_detail.features),
            offer_type=offer_detail.offer_type,
        )

    def to_representation(self, instance):
        """Return the complete created order."""
        return OrderSerializer(
            instance,
            context=self.context,
        ).data


class OrderStatusSerializer(serializers.ModelSerializer):
    """Update only the status of an order."""

    class Meta:
        model = Order
        fields = [
            "status",
        ]

    def to_representation(self, instance):
        """Return the complete updated order."""
        return OrderSerializer(
            instance,
            context=self.context,
        ).data