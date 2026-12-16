from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from offers_app.models import Offer
from reviews_app.models import Review


User = get_user_model()


class BaseInfoEmptyAPITestCase(APITestCase):
    """Test marketplace statistics without data."""

    def test_empty_statistics(self):
        """Return zero values for an empty database."""
        response = self.client.get(
            reverse("base-info")
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(response.data["review_count"], 0)
        self.assertEqual(
            response.data["average_rating"],
            0.0,
        )
        self.assertEqual(
            response.data["business_profile_count"],
            0,
        )
        self.assertEqual(response.data["offer_count"], 0)


class BaseInfoAPITestCase(APITestCase):
    """Test calculated marketplace statistics."""

    @classmethod
    def setUpTestData(cls):
        """Create users, offers and reviews."""
        cls.customer = User.objects.create_user(
            username="base_info_customer",
            type="customer",
        )
        cls.first_business = User.objects.create_user(
            username="base_info_business_one",
            type="business",
        )
        cls.second_business = User.objects.create_user(
            username="base_info_business_two",
            type="business",
        )

        Offer.objects.create(
            user=cls.first_business,
            title="First Offer",
            description="First description.",
        )
        Offer.objects.create(
            user=cls.second_business,
            title="Second Offer",
            description="Second description.",
        )

        Review.objects.create(
            business_user=cls.first_business,
            reviewer=cls.customer,
            rating=4,
            description="Good service.",
        )
        Review.objects.create(
            business_user=cls.second_business,
            reviewer=cls.customer,
            rating=5,
            description="Excellent service.",
        )

        cls.url = reverse("base-info")

    def test_base_info_is_public(self):
        """Allow access without authentication."""
        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

    def test_calculated_statistics(self):
        """Return correct marketplace statistics."""
        response = self.client.get(self.url)

        self.assertEqual(response.data["review_count"], 2)
        self.assertEqual(
            response.data["average_rating"],
            4.5,
        )
        self.assertEqual(
            response.data["business_profile_count"],
            2,
        )
        self.assertEqual(response.data["offer_count"], 2)