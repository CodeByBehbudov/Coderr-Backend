from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase

from offers_app.api.serializers import (
    OfferDetailSerializer,
    OfferSerializer,
)
from offers_app.models import Offer, OfferDetail


User = get_user_model()


class OfferDetailSerializerTestCase(SimpleTestCase):
    """Test validation of individual offer packages."""

    def setUp(self):
        """Prepare valid package data."""
        self.data = {
            "title": "Basic Package",
            "revisions": 2,
            "delivery_time_in_days": 5,
            "price": "100.00",
            "features": ["Web Development"],
            "offer_type": "basic",
        }

    def test_valid_package(self):
        """Accept valid package data."""
        serializer = OfferDetailSerializer(data=self.data)

        self.assertTrue(
            serializer.is_valid(),
            serializer.errors,
        )

    def test_invalid_offer_type(self):
        """Reject an invalid package type."""
        self.data["offer_type"] = "invalid"
        serializer = OfferDetailSerializer(data=self.data)

        self.assertFalse(serializer.is_valid())
        self.assertIn("offer_type", serializer.errors)

    def test_negative_price(self):
        """Reject a negative package price."""
        self.data["price"] = "-100.00"
        serializer = OfferDetailSerializer(data=self.data)

        self.assertFalse(serializer.is_valid())
        self.assertIn("price", serializer.errors)


class OfferSerializerTestCase(TestCase):
    """Test offers containing three packages."""

    def setUp(self):
        """Prepare a business user and valid offer data."""
        self.user = User.objects.create_user(
            username="business_serializer_test",
            password="TestPassword2026!",
            type="business",
        )

        self.data = {
            "title": "Web Development",
            "description": "Professional website development.",
            "details": [
                {
                    "title": "Basic Package",
                    "revisions": 1,
                    "delivery_time_in_days": 7,
                    "price": "100.00",
                    "features": ["Landing Page"],
                    "offer_type": "basic",
                },
                {
                    "title": "Standard Package",
                    "revisions": 3,
                    "delivery_time_in_days": 10,
                    "price": "250.00",
                    "features": [
                        "Multi-page Website",
                        "Responsive Design",
                    ],
                    "offer_type": "standard",
                },
                {
                    "title": "Premium Package",
                    "revisions": 5,
                    "delivery_time_in_days": 14,
                    "price": "500.00",
                    "features": [
                        "Complete Website",
                        "Responsive Design",
                        "API Integration",
                    ],
                    "offer_type": "premium",
                },
            ],
        }

    def test_create_offer_with_three_packages(self):
        """Create an offer and all three packages."""
        serializer = OfferSerializer(data=self.data)

        self.assertTrue(
            serializer.is_valid(),
            serializer.errors,
        )

        offer = serializer.save(user=self.user)

        self.assertEqual(Offer.objects.count(), 1)
        self.assertEqual(OfferDetail.objects.count(), 3)
        self.assertEqual(offer.user, self.user)
        self.assertEqual(offer.details.count(), 3)

    def test_reject_offer_with_missing_package(self):
        """Reject an offer without all three packages."""
        self.data["details"].pop()
        serializer = OfferSerializer(data=self.data)

        self.assertFalse(serializer.is_valid())
        self.assertIn("details", serializer.errors)

    def test_reject_duplicate_package_type(self):
        """Reject duplicate package types."""
        self.data["details"][2]["offer_type"] = "standard"
        serializer = OfferSerializer(data=self.data)

        self.assertFalse(serializer.is_valid())
        self.assertIn("details", serializer.errors)