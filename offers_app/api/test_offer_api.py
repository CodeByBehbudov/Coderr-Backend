from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from offers_app.models import Offer, OfferDetail


User = get_user_model()


class OfferAPITestCase(APITestCase):
    """Test offer endpoints and permissions."""

    def setUp(self):
        """Create users, an offer and three packages."""
        self.business_user = User.objects.create_user(
            username="business_api_test",
            password="TestPassword2026!",
            type="business",
        )
        self.other_business_user = User.objects.create_user(
            username="other_business_api_test",
            password="TestPassword2026!",
            type="business",
        )
        self.customer_user = User.objects.create_user(
            username="customer_api_test",
            password="TestPassword2026!",
            type="customer",
        )

        self.offer = Offer.objects.create(
            user=self.business_user,
            title="Existing Web Offer",
            description="Existing offer description.",
        )

        self.basic_detail = OfferDetail.objects.create(
            offer=self.offer,
            title="Basic Package",
            revisions=1,
            delivery_time_in_days=7,
            price=Decimal("100.00"),
            features=["Landing Page"],
            offer_type="basic",
        )
        self.standard_detail = OfferDetail.objects.create(
            offer=self.offer,
            title="Standard Package",
            revisions=3,
            delivery_time_in_days=10,
            price=Decimal("250.00"),
            features=[
                "Multi-page Website",
                "Responsive Design",
            ],
            offer_type="standard",
        )
        self.premium_detail = OfferDetail.objects.create(
            offer=self.offer,
            title="Premium Package",
            revisions=5,
            delivery_time_in_days=14,
            price=Decimal("500.00"),
            features=[
                "Complete Website",
                "API Integration",
            ],
            offer_type="premium",
        )

        self.offer_list_url = reverse("offer-list")
        self.offer_detail_url = reverse(
            "offer-detail",
            args=[self.offer.id],
        )
        self.package_detail_url = reverse(
            "offerdetail-detail",
            args=[self.basic_detail.id],
        )

    def get_offer_data(self):
        """Return valid data for creating or updating an offer."""
        return {
            "title": "New Web Development Offer",
            "description": "Professional website development.",
            "details": [
                {
                    "title": "New Basic Package",
                    "revisions": 1,
                    "delivery_time_in_days": 5,
                    "price": "120.00",
                    "features": ["Landing Page"],
                    "offer_type": "basic",
                },
                {
                    "title": "New Standard Package",
                    "revisions": 3,
                    "delivery_time_in_days": 8,
                    "price": "300.00",
                    "features": [
                        "Multi-page Website",
                        "Responsive Design",
                    ],
                    "offer_type": "standard",
                },
                {
                    "title": "New Premium Package",
                    "revisions": 5,
                    "delivery_time_in_days": 12,
                    "price": "600.00",
                    "features": [
                        "Complete Website",
                        "Responsive Design",
                        "API Integration",
                    ],
                    "offer_type": "premium",
                },
            ],
        }

    def test_public_can_list_offers(self):
        """Allow unauthenticated users to list offers."""
        response = self.client.get(self.offer_list_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

    def test_business_user_can_create_offer(self):
        """Allow a business user to create an offer."""
        self.client.force_authenticate(
            user=self.business_user,
        )

        response = self.client.post(
            self.offer_list_url,
            self.get_offer_data(),
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
            response.data,
        )
        self.assertEqual(Offer.objects.count(), 2)
        self.assertEqual(OfferDetail.objects.count(), 6)

        created_offer = Offer.objects.latest("id")
        self.assertEqual(
            created_offer.user,
            self.business_user,
        )
        self.assertEqual(created_offer.details.count(), 3)

    def test_customer_cannot_create_offer(self):
        """Reject offer creation by a customer."""
        self.client.force_authenticate(
            user=self.customer_user,
        )

        response = self.client.post(
            self.offer_list_url,
            self.get_offer_data(),
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_offer_detail_requires_authentication(self):
        """Reject unauthenticated offer detail requests."""
        response = self.client.get(
            self.offer_detail_url,
        )

        self.assertIn(
            response.status_code,
            [
                status.HTTP_401_UNAUTHORIZED,
                status.HTTP_403_FORBIDDEN,
            ],
        )

    def test_owner_can_update_offer(self):
        """Allow the owner to update an offer."""
        self.client.force_authenticate(
            user=self.business_user,
        )

        response = self.client.patch(
            self.offer_detail_url,
            {
                "title": "Updated Offer Title",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
            response.data,
        )

        self.offer.refresh_from_db()
        self.assertEqual(
            self.offer.title,
            "Updated Offer Title",
        )

    def test_owner_can_update_packages(self):
        """Allow the owner to update all three packages."""
        self.client.force_authenticate(
            user=self.business_user,
        )
        update_data = self.get_offer_data()

        response = self.client.patch(
            self.offer_detail_url,
            {
                "details": update_data["details"],
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
            response.data,
        )

        self.basic_detail.refresh_from_db()
        self.assertEqual(
            self.basic_detail.price,
            Decimal("120.00"),
        )
        self.assertEqual(
            self.basic_detail.title,
            "New Basic Package",
        )

    def test_non_owner_cannot_delete_offer(self):
        """Reject deletion by another business user."""
        self.client.force_authenticate(
            user=self.other_business_user,
        )

        response = self.client.delete(
            self.offer_detail_url,
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertTrue(
            Offer.objects.filter(
                id=self.offer.id,
            ).exists()
        )

    def test_authenticated_user_can_get_package(self):
        """Allow authenticated users to retrieve a package."""
        self.client.force_authenticate(
            user=self.customer_user,
        )

        response = self.client.get(
            self.package_detail_url,
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            response.data["offer_type"],
            "basic",
        )