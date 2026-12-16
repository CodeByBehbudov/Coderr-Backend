from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

from orders_app.models import Order


User = get_user_model()


class OrderModelTestCase(TestCase):
    """Test the Order database model."""

    def setUp(self):
        """Create users and a valid order."""
        self.customer = User.objects.create_user(
            username="order_customer",
            password="TestPassword2026!",
            type="customer",
        )
        self.business = User.objects.create_user(
            username="order_business",
            password="TestPassword2026!",
            type="business",
        )

        self.order = Order.objects.create(
            customer_user=self.customer,
            business_user=self.business,
            title="Basic Website Package",
            revisions=2,
            delivery_time_in_days=7,
            price=Decimal("150.00"),
            features=[
                "Landing Page",
                "Responsive Design",
            ],
            offer_type="basic",
        )

    def test_create_order_with_default_status(self):
        """Create an order with in-progress status."""
        self.assertEqual(
            self.order.status,
            Order.Status.IN_PROGRESS,
        )
        self.assertEqual(
            self.order.customer_user,
            self.customer,
        )
        self.assertEqual(
            self.order.business_user,
            self.business,
        )
        self.assertEqual(
            self.order.price,
            Decimal("150.00"),
        )

    def test_order_string_representation(self):
        """Return a readable order description."""
        expected_value = (
            f"Order {self.order.id}: "
            f"{self.customer} - "
            f"{self.order.title}"
        )

        self.assertEqual(
            str(self.order),
            expected_value,
        )

    def test_user_order_relations(self):
        """Provide customer and business order relations."""
        self.assertEqual(
            self.customer.customer_orders.count(),
            1,
        )
        self.assertEqual(
            self.business.business_orders.count(),
            1,
        )

    def test_negative_price_is_invalid(self):
        """Reject a negative order price."""
        self.order.price = Decimal("-10.00")

        with self.assertRaises(ValidationError):
            self.order.full_clean()