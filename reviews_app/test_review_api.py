from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from reviews_app.models import Review


User = get_user_model()


class ReviewAPITestCase(APITestCase):
    """Test review endpoints and permissions."""

    @classmethod
    def setUpTestData(cls):
        """Create users and reviews for API tests."""
        cls.customer = User.objects.create_user(
            username="review_api_customer",
            type="customer",
        )
        cls.other_customer = User.objects.create_user(
            username="review_api_other_customer",
            type="customer",
        )
        cls.business = User.objects.create_user(
            username="review_api_business",
            type="business",
        )
        cls.other_business = User.objects.create_user(
            username="review_api_other_business",
            type="business",
        )

        cls.review = Review.objects.create(
            business_user=cls.business,
            reviewer=cls.customer,
            rating=5,
            description="Excellent service.",
        )

        cls.other_review = Review.objects.create(
            business_user=cls.other_business,
            reviewer=cls.other_customer,
            rating=3,
            description="Good service.",
        )

        cls.list_url = reverse("review-list")
        cls.detail_url = reverse(
            "review-detail",
            args=[cls.review.id],
        )

    def test_authentication_required(self):
        """Reject unauthenticated requests."""
        response = self.client.get(self.list_url)

        self.assertIn(
            response.status_code,
            [
                status.HTTP_401_UNAUTHORIZED,
                status.HTTP_403_FORBIDDEN,
            ],
        )

    def test_authenticated_user_can_list_reviews(self):
        """Allow authenticated users to list reviews."""
        self.client.force_authenticate(user=self.business)

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 2)

    def test_customer_can_create_review(self):
        """Allow customers to create reviews."""
        self.client.force_authenticate(user=self.customer)

        response = self.client.post(
            self.list_url,
            {
                "business_user": self.other_business.id,
                "rating": 4,
                "description": "Very good service.",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
            response.data,
        )
        self.assertEqual(response.data["reviewer"], self.customer.id)
        self.assertEqual(Review.objects.count(), 3)

    def test_business_cannot_create_review(self):
        """Reject review creation by business users."""
        self.client.force_authenticate(user=self.business)

        response = self.client.post(
            self.list_url,
            {
                "business_user": self.other_business.id,
                "rating": 5,
                "description": "Excellent.",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 403)

    def test_duplicate_review_is_rejected(self):
        """Reject duplicate reviews."""
        self.client.force_authenticate(user=self.customer)

        response = self.client.post(
            self.list_url,
            {
                "business_user": self.business.id,
                "rating": 4,
                "description": "Second review.",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Review.objects.count(), 2)

    def test_author_can_update_review(self):
        """Allow authors to update their reviews."""
        self.client.force_authenticate(user=self.customer)

        response = self.client.patch(
            self.detail_url,
            {
                "rating": 4,
                "description": "Updated review.",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 200)

        self.review.refresh_from_db()

        self.assertEqual(self.review.rating, 4)
        self.assertEqual(
            self.review.description,
            "Updated review.",
        )

    def test_other_user_cannot_update_review(self):
        """Reject changes by another customer."""
        self.client.force_authenticate(
            user=self.other_customer,
        )

        response = self.client.patch(
            self.detail_url,
            {"rating": 1},
            format="json",
        )

        self.assertEqual(response.status_code, 403)

        self.review.refresh_from_db()
        self.assertEqual(self.review.rating, 5)

    def test_author_can_delete_review(self):
        """Allow authors to delete their reviews."""
        self.client.force_authenticate(user=self.customer)

        response = self.client.delete(self.detail_url)

        self.assertEqual(response.status_code, 204)
        self.assertFalse(
            Review.objects.filter(
                id=self.review.id,
            ).exists()
        )

    def test_other_user_cannot_delete_review(self):
        """Reject deletion by another customer."""
        self.client.force_authenticate(
            user=self.other_customer,
        )

        response = self.client.delete(self.detail_url)

        self.assertEqual(response.status_code, 403)
        self.assertTrue(
            Review.objects.filter(
                id=self.review.id,
            ).exists()
        )

    def test_filter_by_business_user(self):
        """Filter reviews by business user."""
        self.client.force_authenticate(user=self.customer)

        response = self.client.get(
            self.list_url,
            {"business_user_id": self.business.id},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]["id"],
            self.review.id,
        )

    def test_filter_by_reviewer(self):
        """Filter reviews by reviewer."""
        self.client.force_authenticate(user=self.customer)

        response = self.client.get(
            self.list_url,
            {"reviewer_id": self.other_customer.id},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]["id"],
            self.other_review.id,
        )

    def test_order_by_rating(self):
        """Sort reviews by rating."""
        self.client.force_authenticate(user=self.customer)

        response = self.client.get(
            self.list_url,
            {"ordering": "rating"},
        )

        self.assertEqual(response.status_code, 200)

        ratings = [
            review["rating"]
            for review in response.data
        ]

        self.assertEqual(ratings, [3, 5])

    def test_invalid_business_filter(self):
        """Reject an invalid business user ID."""
        self.client.force_authenticate(user=self.customer)

        response = self.client.get(
            self.list_url,
            {"business_user_id": "invalid"},
        )

        self.assertEqual(response.status_code, 400)

    def test_invalid_reviewer_filter(self):
        """Reject an invalid reviewer ID."""
        self.client.force_authenticate(user=self.customer)

        response = self.client.get(
            self.list_url,
            {"reviewer_id": "invalid"},
        )

        self.assertEqual(response.status_code, 400)