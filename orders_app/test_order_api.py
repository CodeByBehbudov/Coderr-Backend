from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from offers_app.models import Offer, OfferDetail
from orders_app.models import Order


User = get_user_model()


class OrderAPITestCase(APITestCase):
    """Test order endpoints and permissions."""

    def setUp(self):
        """Create users, packages and orders."""
        self.customer = User.objects.create_user(
            username="api_customer",
            password="TestPassword2026!",
            type="customer",
        )
        self.other_customer = User.objects.create_user(
            username="other_api_customer",
            password="TestPassword2026!",
            type="customer",
        )
        self.business = User.objects.create_user(
            username="api_business",
            password="TestPassword2026!",
            type="business",
        )
        self.other_business = User.objects.create_user(
            username="other_api_business",
            password="TestPassword2026!",
            type="business",
        )
        self.staff_user = User.objects.create_user(
            username="api_staff",
            password="TestPassword2026!",
            type="business",
        )
        self.staff_user.is_staff = True
        self.staff_user.save(
            update_fields=["is_staff"],
        )

        self.offer = Offer.objects.create(
            user=self.business,
            title="API Development",
            description="Professional API service.",
        )
        self.offer_detail = OfferDetail.objects.create(
            offer=self.offer,
            title="Standard API Package",
            revisions=3,
            delivery_time_in_days=10,
            price=Decimal("350.00"),
            features=[
                "REST API",
                "Authentication",
            ],
            offer_type="standard",
        )

        self.active_order = self.create_order(
            customer=self.customer,
            business=self.business,
            status_value=Order.Status.IN_PROGRESS,
        )
        self.completed_order = self.create_order(
            customer=self.customer,
            business=self.business,
            status_value=Order.Status.COMPLETED,
        )
        self.foreign_order = self.create_order(
            customer=self.other_customer,
            business=self.other_business,
            status_value=Order.Status.IN_PROGRESS,
        )

        self.order_list_url = reverse("order-list")
        self.order_detail_url = reverse(
            "order-detail",
            args=[self.active_order.id],
        )
        self.order_count_url = reverse(
            "order-count",
            args=[self.business.id],
        )
        self.completed_count_url = reverse(
            "completed-order-count",
            args=[self.business.id],
        )

    def create_order(
        self,
        customer,
        business,
        status_value,
    ):
        """Create an order for API tests."""
        return Order.objects.create(
            customer_user=customer,
            business_user=business,
            title="Standard API Package",
            revisions=3,
            delivery_time_in_days=10,
            price=Decimal("350.00"),
            features=[
                "REST API",
                "Authentication",
            ],
            offer_type="standard",
            status=status_value,
        )

    def test_order_list_requires_authentication(self):
        """Reject unauthenticated order list requests."""
        response = self.client.get(
            self.order_list_url,
        )

        self.assertIn(
            response.status_code,
            [
                status.HTTP_401_UNAUTHORIZED,
                status.HTTP_403_FORBIDDEN,
            ],
        )

    def test_customer_can_create_order(self):
        """Allow a customer to create an order."""
        self.client.force_authenticate(
            user=self.customer,
        )

        response = self.client.post(
            self.order_list_url,
            {
                "offer_detail_id": self.offer_detail.id,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
            response.data,
        )

        created_order = Order.objects.latest("id")

        self.assertEqual(
            created_order.customer_user,
            self.customer,
        )
        self.assertEqual(
            created_order.business_user,
            self.business,
        )
        self.assertEqual(
            created_order.price,
            self.offer_detail.price,
        )
        self.assertEqual(
            response.data["status"],
            "in_progress",
        )

    def test_business_cannot_create_order(self):
        """Reject order creation by a business user."""
        self.client.force_authenticate(
            user=self.business,
        )

        response = self.client.post(
            self.order_list_url,
            {
                "offer_detail_id": self.offer_detail.id,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_list_contains_only_users_own_orders(self):
        """Return only orders involving the current user."""
        self.client.force_authenticate(
            user=self.customer,
        )

        response = self.client.get(
            self.order_list_url,
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        returned_ids = {
            order["id"]
            for order in response.data
        }

        self.assertEqual(
            returned_ids,
            {
                self.active_order.id,
                self.completed_order.id,
            },
        )
        self.assertNotIn(
            self.foreign_order.id,
            returned_ids,
        )

    def test_assigned_business_can_update_status(self):
        """Allow the assigned business user to update status."""
        self.client.force_authenticate(
            user=self.business,
        )

        response = self.client.patch(
            self.order_detail_url,
            {
                "status": "completed",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
            response.data,
        )

        self.active_order.refresh_from_db()

        self.assertEqual(
            self.active_order.status,
            Order.Status.COMPLETED,
        )

    def test_customer_cannot_update_status(self):
        """Reject status updates by the customer."""
        self.client.force_authenticate(
            user=self.customer,
        )

        response = self.client.patch(
            self.order_detail_url,
            {
                "status": "completed",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_other_business_cannot_update_status(self):
        """Reject status updates by another business."""
        self.client.force_authenticate(
            user=self.other_business,
        )

        response = self.client.patch(
            self.order_detail_url,
            {
                "status": "completed",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_non_staff_cannot_delete_order(self):
        """Reject deletion by a regular business user."""
        self.client.force_authenticate(
            user=self.business,
        )

        response = self.client.delete(
            self.order_detail_url,
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertTrue(
            Order.objects.filter(
                id=self.active_order.id,
            ).exists()
        )

    def test_staff_user_can_delete_order(self):
        """Allow a staff user to delete an order."""
        self.client.force_authenticate(
            user=self.staff_user,
        )

        response = self.client.delete(
            self.order_detail_url,
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT,
        )
        self.assertFalse(
            Order.objects.filter(
                id=self.active_order.id,
            ).exists()
        )

    def test_active_order_count(self):
        """Return the number of active business orders."""
        self.client.force_authenticate(
            user=self.customer,
        )

        response = self.client.get(
            self.order_count_url,
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            response.data["order_count"],
            1,
        )

    def test_completed_order_count(self):
        """Return the number of completed business orders."""
        self.client.force_authenticate(
            user=self.customer,
        )

        response = self.client.get(
            self.completed_count_url,
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            response.data["completed_order_count"],
            1,
        )