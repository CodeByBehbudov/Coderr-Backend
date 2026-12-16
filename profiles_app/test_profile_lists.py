from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase


User = get_user_model()


class ProfileListTestCase(APITestCase):
    """Test business and customer profile lists."""

    def setUp(self):
        """Create customer and business accounts."""
        self.customer = User.objects.create_user(
            username="customer_test",
            type="customer",
        )
        self.business = User.objects.create_user(
            username="business_test",
            type="business",
        )
        self.client.force_authenticate(user=self.customer)

    def test_business_list(self):
        """Return only business profiles."""
        response = self.client.get("/api/profiles/business/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["user"], self.business.id)
        self.assertEqual(response.data[0]["type"], "business")

    def test_customer_list(self):
        """Return only customer profiles."""
        response = self.client.get("/api/profiles/customer/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["user"], self.customer.id)
        self.assertEqual(response.data[0]["type"], "customer")

    def test_business_list_unauthenticated(self):
        """Reject unauthenticated business list requests."""
        self.client.force_authenticate(user=None)
        response = self.client.get("/api/profiles/business/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_customer_list_unauthenticated(self):
        """Reject unauthenticated customer list requests."""
        self.client.force_authenticate(user=None)
        response = self.client.get("/api/profiles/customer/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
