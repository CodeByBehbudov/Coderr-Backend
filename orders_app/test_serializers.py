from decimal import Decimal
from types import SimpleNamespace

from django.contrib.auth import get_user_model
from django.test import TestCase

from offers_app.models import Offer, OfferDetail
from orders_app.api.serializers import (
    OrderCreateSerializer,
    OrderStatusSerializer,
)
from orders_app.models import Order


User = get_user_model()


class OrderSerializerTestCase(TestCase):
    """Test order creation and status serializers."""

    def setUp(self):
        """Create users and an offer package."""
        self.customer = User.objects.create_user(
            username="serializer_customer",
            password="TestPassword2026!",
            type="customer",
        )
        self.business = User.objects.create_user(
            username="serializer_business",
            password="TestPassword2026!",
            type="business",
        )

        self.offer = Offer.objects.create(
            user=self.business,
            title="Backend Development",
            description="Professional backend service.",
        )

        self.offer_detail = OfferDetail.objects.create(
            offer=self.offer,
            title="Basic Backend Package",
            revisions=2,
            delivery_time_in_days=7,
            price=Decimal("200.00"),
            features=[
                "REST API",
                "Database Integration",
            ],
            offer_type="basic",
        )

        self.request = SimpleNamespace(
            user=self.customer,
        )

    def create_order(self):
        """Create an order through the serializer."""
        serializer = OrderCreateSerializer(
            data={
                "offer_detail_id": self.offer_detail.id,
            },
            context={
                "request": self.request,
            },
        )

        self.assertTrue(
            serializer.is_valid(),
            serializer.errors,
        )

        return serializer.save()

    def test_create_order_from_offer_package(self):
        """Copy all package information into an order."""
        order = self.create_order()

        self.assertEqual(
            order.customer_user,
            self.customer,
        )
        self.assertEqual(
            order.business_user,
            self.business,
        )
        self.assertEqual(
            order.title,
            self.offer_detail.title,
        )
        self.assertEqual(
            order.price,
            self.offer_detail.price,
        )
        self.assertEqual(
            order.features,
            self.offer_detail.features,
        )
        self.assertEqual(
            order.status,
            Order.Status.IN_PROGRESS,
        )

    def test_invalid_offer_detail_id(self):
        """Reject an unknown offer package ID."""
        serializer = OrderCreateSerializer(
            data={
                "offer_detail_id": 999999,
            },
            context={
                "request": self.request,
            },
        )

        self.assertFalse(serializer.is_valid())
        self.assertIn(
            "offer_detail_id",
            serializer.errors,
        )

    def test_order_keeps_package_snapshot(self):
        """Keep order data when the package later changes."""
        order = self.create_order()

        self.offer_detail.title = "Changed Package"
        self.offer_detail.price = Decimal("999.00")
        self.offer_detail.features = ["Changed Feature"]
        self.offer_detail.save()

        order.refresh_from_db()

        self.assertEqual(
            order.title,
            "Basic Backend Package",
        )
        self.assertEqual(
            order.price,
            Decimal("200.00"),
        )
        self.assertEqual(
            order.features,
            [
                "REST API",
                "Database Integration",
            ],
        )

    def test_update_order_status(self):
        """Update an order to completed status."""
        order = self.create_order()
        serializer = OrderStatusSerializer(
            order,
            data={
                "status": "completed",
            },
            partial=True,
        )

        self.assertTrue(
            serializer.is_valid(),
            serializer.errors,
        )

        updated_order = serializer.save()

        self.assertEqual(
            updated_order.status,
            Order.Status.COMPLETED,
        )
        self.assertIn(
            "customer_user",
            serializer.data,
        )

    def test_invalid_order_status(self):
        """Reject an unknown order status."""
        order = self.create_order()
        serializer = OrderStatusSerializer(
            order,
            data={
                "status": "invalid",
            },
            partial=True,
        )

        self.assertFalse(serializer.is_valid())
        self.assertIn(
            "status",
            serializer.errors,
        )