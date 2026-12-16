from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase


User = get_user_model()


class ProfileAPITestCase(APITestCase):
    """Test profile retrieval, updates and permissions."""

    def setUp(self):
        """Create two users and authenticate the profile owner."""
        self.user = User.objects.create_user(
            username="profileuser",
            email="profile@example.com",
            type="customer",
        )
        self.other = User.objects.create_user(
            username="businessuser",
            email="business@example.com",
            type="business",
        )
        self.url = f"/api/profile/{self.user.id}/"
        self.other_url = f"/api/profile/{self.other.id}/"
        token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")

    def test_get_own_profile(self):
        """Retrieve the authenticated user's profile."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["user"], self.user.id)
        self.assertEqual(response.data["username"], self.user.username)
        self.assertEqual(response.data["type"], "customer")

    def test_get_other_profile(self):
        """Allow authenticated users to read another profile."""
        response = self.client.get(self.other_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["type"], "business")

    def test_update_own_profile(self):
        """Allow users to update their own profile."""
        data = {"first_name": "Test", "last_name": "User"}
        response = self.client.patch(self.url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, "Test")
        self.assertEqual(self.user.last_name, "User")

    def test_update_other_profile(self):
        """Reject modifications to another user's profile."""
        data = {"first_name": "Unauthorized"}
        response = self.client.patch(
            self.other_url, data, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.other.refresh_from_db()
        self.assertEqual(self.other.first_name, "")

    def test_unauthenticated_access(self):
        """Reject profile access without authentication."""
        self.client.credentials()
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_profile_not_found(self):
        """Return 404 for a nonexistent profile."""
        response = self.client.get("/api/profile/999999/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_duplicate_email(self):
        """Reject an email belonging to another user."""
        data = {"email": self.other.email}
        response = self.client.patch(self.url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("email", response.data)

    def test_invalid_email(self):
        """Reject an invalid email address."""
        data = {"email": "invalid-email"}
        response = self.client.patch(self.url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("email", response.data)
