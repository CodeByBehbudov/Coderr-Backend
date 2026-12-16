from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase

from .models import Offer, OfferDetail


User = get_user_model()


class OfferModelTestCase(TestCase):
    """Test offers and their package models."""

    def setUp(self):
        """Create a business user and an offer."""
        self.user = User.objects.create_user(
            username="business_test",
            type="business",
        )
        self.offer = Offer.objects.create(
            user=self.user,
            title="Web Development",
            description="Professional website development.",
        )

    def create_detail(self, offer_type="basic"):
        """Create an offer package for testing."""
        return OfferDetail.objects.create(
            offer=self.offer,
            title="Development Package",
            revisions=2,
            delivery_time_in_days=5,
            price=Decimal("100.00"),
            features=["Responsive Design"],
            offer_type=offer_type,
        )

    def test_offer_creation(self):
        """Verify that an offer is stored correctly."""
        self.offer.refresh_from_db()
        self.assertEqual(self.offer.user, self.user)
        self.assertEqual(self.offer.title, "Web Development")
        self.assertEqual(str(self.offer), self.offer.title)

    def test_offer_detail_creation(self):
        """Verify that an offer package is stored correctly."""
        detail = self.create_detail()
        detail.refresh_from_db()
        self.assertEqual(detail.offer, self.offer)
        self.assertEqual(detail.price, Decimal("100.00"))
        self.assertEqual(detail.features, ["Responsive Design"])
        self.assertEqual(str(detail), detail.title)

    def test_three_package_types(self):
        """Allow three different package types."""
        for offer_type in ["basic", "standard", "premium"]:
            self.create_detail(offer_type)
        self.assertEqual(self.offer.details.count(), 3)

    def test_duplicate_package_type(self):
        """Reject duplicate package types for one offer."""
        self.create_detail()
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                self.create_detail()

    def test_cascade_delete(self):
        """Delete packages when their offer is deleted."""
        detail = self.create_detail()
        detail_id = detail.pk
        self.offer.delete()
        self.assertFalse(
            OfferDetail.objects.filter(pk=detail_id).exists()
        )
