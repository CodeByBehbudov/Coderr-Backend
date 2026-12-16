from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase


User = get_user_model()


class UserLoginTestCase(APITestCase):
    """Test the Coderr login endpoint."""

    def setUp(self):
        """Create a user and prepare valid credentials."""
        self.url = "/api/login/"
        self.data = {
            "username": "loginuser",
            "password": "StrongPass123!",
        }
        self.user = User.objects.create_user(
            username=self.data["username"],
            email="login@example.com",
            password=self.data["password"],
            type="customer",
        )

    def login(self, **changes):
        """Send login credentials with optional changes."""
        data = {**self.data, **changes}
        return self.client.post(self.url, data, format="json")

    def test_login_success(self):
        """Verify successful login and response fields."""
        response = self.login()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["username"], self.user.username)
        self.assertEqual(response.data["email"], self.user.email)
        self.assertEqual(response.data["user_id"], self.user.id)
        self.assertEqual(
            set(response.data),
            {"token", "username", "email", "user_id"},
        )

    def test_wrong_password(self):
        """Reject an incorrect password."""
        response = self.login(password="WrongPassword123!")
        self.assertEqual(
            response.status_code, status.HTTP_400_BAD_REQUEST
        )
        self.assertFalse(Token.objects.exists())

    def test_unknown_username(self):
        """Reject an unknown username."""
        response = self.login(username="unknownuser")
        self.assertEqual(
            response.status_code, status.HTTP_400_BAD_REQUEST
        )
        self.assertFalse(Token.objects.exists())

    def test_inactive_user(self):
        """Reject login attempts from inactive users."""
        self.user.is_active = False
        self.user.save()
        response = self.login()
        self.assertEqual(
            response.status_code, status.HTTP_400_BAD_REQUEST
        )
        self.assertFalse(Token.objects.exists())

    def test_missing_fields(self):
        """Reject missing login credentials."""
        for field in self.data:
            with self.subTest(field=field):
                data = self.data.copy()
                data.pop(field)
                response = self.client.post(
                    self.url, data, format="json"
                )
                self.assertEqual(response.status_code, 400)
                self.assertIn(field, response.data)

    def test_token_creation(self):
        """Verify that login creates a valid token."""
        response = self.login()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        token = Token.objects.get(user=self.user)
        self.assertEqual(response.data["token"], token.key)

    def test_existing_token(self):
        """Verify that an existing token is reused."""
        token = Token.objects.create(user=self.user)
        response = self.login()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["token"], token.key)
        self.assertEqual(Token.objects.count(), 1)

    def test_business_login(self):
        """Verify successful login for business users."""
        self.user.type = "business"
        self.user.save()
        response = self.login()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
