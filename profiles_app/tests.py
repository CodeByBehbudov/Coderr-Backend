from django.contrib.auth import get_user_model
from django.test import TestCase

from .models import Profile


User = get_user_model()


class ProfileModelTestCase(TestCase):
    """Test automatic profile creation."""

    def test_customer_profile_creation(self):
        """Create a profile for a new customer."""
        user = User.objects.create_user(
            username="customer_test",
            type="customer",
        )
        self.assertTrue(Profile.objects.filter(user=user).exists())

    def test_business_profile_creation(self):
        """Create a profile for a new business user."""
        user = User.objects.create_user(
            username="business_test",
            type="business",
        )
        self.assertTrue(Profile.objects.filter(user=user).exists())

    def test_profile_not_duplicated(self):
        """Prevent duplicate profiles when saving a user."""
        user = User.objects.create_user(
            username="profile_test",
            type="customer",
        )
        user.save()
        self.assertEqual(Profile.objects.filter(user=user).count(), 1)
