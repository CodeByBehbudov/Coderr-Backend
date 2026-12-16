from types import SimpleNamespace

from django.contrib.auth import get_user_model
from django.test import TestCase

from reviews_app.api.serializers import (
    ReviewSerializer,
    ReviewUpdateSerializer,
)
from reviews_app.models import Review


User = get_user_model()


class ReviewSerializerTestCase(TestCase):
    """Test review creation and update serializers."""

    def setUp(self):
        """Create customer and business users."""
        self.customer = User.objects.create_user(
            username="serializer_review_customer",
            password="TestPassword2026!",
            type="customer",
        )
        self.business = User.objects.create_user(
            username="serializer_review_business",
            password="TestPassword2026!",
            type="business",
        )
        self.other_customer = User.objects.create_user(
            username="review_target_customer",
            password="TestPassword2026!",
            type="customer",
        )

        self.request = SimpleNamespace(
            user=self.customer,
        )

        self.valid_data = {
            "business_user": self.business.id,
            "rating": 5,
            "description": "Excellent service.",
        }

    def test_create_valid_review(self):
        """Accept and create a valid review."""
        serializer = ReviewSerializer(
            data=self.valid_data,
            context={
                "request": self.request,
            },
        )

        self.assertTrue(
            serializer.is_valid(),
            serializer.errors,
        )

        review = serializer.save(
            reviewer=self.customer,
        )

        self.assertEqual(
            review.business_user,
            self.business,
        )
        self.assertEqual(
            review.reviewer,
            self.customer,
        )
        self.assertEqual(review.rating, 5)

    def test_reject_duplicate_review(self):
        """Reject a second review for the same business."""
        Review.objects.create(
            business_user=self.business,
            reviewer=self.customer,
            rating=4,
            description="First review.",
        )

        serializer = ReviewSerializer(
            data=self.valid_data,
            context={
                "request": self.request,
            },
        )

        self.assertFalse(serializer.is_valid())
        self.assertIn(
            "non_field_errors",
            serializer.errors,
        )

    def test_reject_customer_as_review_target(self):
        """Reject reviews targeting a customer user."""
        self.valid_data["business_user"] = (
            self.other_customer.id
        )

        serializer = ReviewSerializer(
            data=self.valid_data,
            context={
                "request": self.request,
            },
        )

        self.assertFalse(serializer.is_valid())
        self.assertIn(
            "business_user",
            serializer.errors,
        )

    def test_reject_invalid_rating(self):
        """Reject a rating outside one to five."""
        self.valid_data["rating"] = 6

        serializer = ReviewSerializer(
            data=self.valid_data,
            context={
                "request": self.request,
            },
        )

        self.assertFalse(serializer.is_valid())
        self.assertIn(
            "rating",
            serializer.errors,
        )

    def test_update_rating_and_description(self):
        """Update allowed review fields."""
        review = Review.objects.create(
            business_user=self.business,
            reviewer=self.customer,
            rating=3,
            description="Good service.",
        )

        serializer = ReviewUpdateSerializer(
            review,
            data={
                "rating": 5,
                "description": "Excellent service.",
            },
            partial=True,
        )

        self.assertTrue(
            serializer.is_valid(),
            serializer.errors,
        )

        updated_review = serializer.save()

        self.assertEqual(updated_review.rating, 5)
        self.assertEqual(
            updated_review.description,
            "Excellent service.",
        )
        self.assertIn(
            "business_user",
            serializer.data,
        )