from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase

from reviews_app.models import Review


User = get_user_model()


class ReviewModelTestCase(TestCase):
    """Test the Review database model."""

    def setUp(self):
        """Create users and a valid review."""
        self.customer = User.objects.create_user(
            username="review_customer",
            password="TestPassword2026!",
            type="customer",
        )
        self.business = User.objects.create_user(
            username="review_business",
            password="TestPassword2026!",
            type="business",
        )

        self.review = Review.objects.create(
            business_user=self.business,
            reviewer=self.customer,
            rating=5,
            description="Excellent service.",
        )

    def test_create_review(self):
        """Create a review with valid data."""
        self.assertEqual(
            self.review.business_user,
            self.business,
        )
        self.assertEqual(
            self.review.reviewer,
            self.customer,
        )
        self.assertEqual(self.review.rating, 5)
        self.assertEqual(
            self.review.description,
            "Excellent service.",
        )

    def test_review_string_representation(self):
        """Return a readable review description."""
        expected_value = (
            f"Review {self.review.id}: "
            f"{self.customer} rated "
            f"{self.business}"
        )

        self.assertEqual(
            str(self.review),
            expected_value,
        )

    def test_rating_must_be_between_one_and_five(self):
        """Reject ratings outside the allowed range."""
        for invalid_rating in [0, 6]:
            with self.subTest(
                rating=invalid_rating,
            ):
                self.review.rating = invalid_rating

                with self.assertRaises(ValidationError):
                    self.review.full_clean()

    def test_customer_can_review_business_only_once(self):
        """Reject duplicate reviews for one business."""
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Review.objects.create(
                    business_user=self.business,
                    reviewer=self.customer,
                    rating=4,
                    description="Second review.",
                )