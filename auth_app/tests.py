from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase


User = get_user_model()


class UserRegistrationTestCase(APITestCase):
    """Test the Coderr registration endpoint."""

    def setUp(self):
        """Prepare valid registration data."""
        self.url = "/api/registration/"
        self.data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "StrongPass123!",
            "repeated_password": "StrongPass123!",
            "type": "customer",
        }

    def register(self, **changes):
        """Send registration data with optional changes."""
        data = {**self.data, **changes}
        return self.client.post(self.url, data, format="json")

    def assert_invalid(self, response, field):
        """Check that invalid data is rejected."""
        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertIn(field, response.data)

    def test_register_customer_success(self):
        """Register a customer and verify the response."""
        response = self.register()
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(username=self.data["username"])
        self.assertEqual(user.type, "customer")
        self.assertEqual(response.data["username"], user.username)
        self.assertEqual(response.data["email"], user.email)
        self.assertEqual(response.data["user_id"], user.id)
        self.assertEqual(
            set(response.data),
            {"token", "username", "email", "user_id"},
        )

    def test_register_business_success(self):
        """Register a business user."""
        response = self.register(type="business")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(username=self.data["username"])
        self.assertEqual(user.type, "business")

    def test_password_mismatch(self):
        """Reject passwords that do not match."""
        response = self.register(repeated_password="Different123!")
        self.assert_invalid(response, "repeated_password")
        self.assertFalse(User.objects.exists())

    def test_weak_password(self):
        """Reject weak passwords."""
        response = self.register(
            password="123",
            repeated_password="123",
        )
        self.assert_invalid(response, "password")
        self.assertFalse(User.objects.exists())

    def test_duplicate_username(self):
        """Reject an existing username."""
        first = self.register()
        self.assertEqual(first.status_code, status.HTTP_201_CREATED)
        response = self.register(email="other@example.com")
        self.assert_invalid(response, "username")
        self.assertEqual(User.objects.count(), 1)

    def test_duplicate_email(self):
        """Reject an existing email address."""
        first = self.register()
        self.assertEqual(first.status_code, status.HTTP_201_CREATED)
        response = self.register(username="otheruser")
        self.assert_invalid(response, "email")
        self.assertEqual(User.objects.count(), 1)

    def test_duplicate_email_case_insensitive(self):
        """Reject duplicate emails with different letter case."""
        first = self.register()
        self.assertEqual(first.status_code, status.HTTP_201_CREATED)
        response = self.register(
            username="otheruser",
            email="TEST@EXAMPLE.COM",
        )
        self.assert_invalid(response, "email")
        self.assertEqual(User.objects.count(), 1)

    def test_invalid_email(self):
        """Reject an invalid email address."""
        response = self.register(email="invalid-email")
        self.assert_invalid(response, "email")
        self.assertFalse(User.objects.exists())

    def test_invalid_type(self):
        """Reject an unsupported account type."""
        response = self.register(type="invalid")
        self.assert_invalid(response, "type")
        self.assertFalse(User.objects.exists())

    def test_missing_required_fields(self):
        """Verify that every registration field is required."""
        for field in self.data:
            with self.subTest(field=field):
                data = self.data.copy()
                data.pop(field)
                response = self.client.post(
                    self.url, data, format="json"
                )
                self.assert_invalid(response, field)
        self.assertFalse(User.objects.exists())

    def test_password_is_hashed(self):
        """Verify that the password is securely hashed."""
        response = self.register()
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(username=self.data["username"])
        self.assertNotEqual(user.password, self.data["password"])
        self.assertTrue(user.check_password(self.data["password"]))

    def test_token_creation(self):
        """Verify that the returned token exists in the database."""
        response = self.register()
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(username=self.data["username"])
        token = Token.objects.get(user=user)
        self.assertEqual(response.data["token"], token.key)

