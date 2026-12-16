from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from offers_app.models import Offer, OfferDetail


User = get_user_model()


class OfferFilterAPITestCase(APITestCase):
    """Test offer list fields, filters and pagination."""

    def setUp(self):
        """Create users and offers for list tests."""
        self.first_user = User.objects.create_user(
            username="python_business",
            first_name="Python",
            last_name="Developer",
            password="TestPassword2026!",
            type="business",
        )
        self.second_user = User.objects.create_user(
            username="design_business",
            first_name="Design",
            last_name="Professional",
            password="TestPassword2026!",
            type="business",
        )

        self.first_offer = self.create_offer(
            user=self.first_user,
            title="Python API Development",
            description="Professional backend development.",
            minimum_price=Decimal("100.00"),
            minimum_delivery_time=5,
        )
        self.second_offer = self.create_offer(
            user=self.second_user,
            title="Logo Design",
            description="Professional graphic design.",
            minimum_price=Decimal("300.00"),
            minimum_delivery_time=10,
        )

        self.offer_list_url = reverse("offer-list")

    def create_offer(
        self,
        user,
        title,
        description,
        minimum_price,
        minimum_delivery_time,
    ):
        """Create an offer with three packages."""
        offer = Offer.objects.create(
            user=user,
            title=title,
            description=description,
        )

        packages = [
            (
                "basic",
                minimum_price,
                minimum_delivery_time,
            ),
            (
                "standard",
                minimum_price + Decimal("100.00"),
                minimum_delivery_time + 2,
            ),
            (
                "premium",
                minimum_price + Decimal("200.00"),
                minimum_delivery_time + 4,
            ),
        ]

        for offer_type, price, delivery_time in packages:
            OfferDetail.objects.create(
                offer=offer,
                title=f"{offer_type.title()} Package",
                revisions=2,
                delivery_time_in_days=delivery_time,
                price=price,
                features=["Professional Service"],
                offer_type=offer_type,
            )

        return offer

    def test_offer_list_is_paginated_and_has_required_fields(self):
        """Return paginated offers with calculated fields."""
        response = self.client.get(
            self.offer_list_url,
            {
                "page_size": 1,
                "ordering": "min_price",
            },
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(response.data["count"], 2)
        self.assertEqual(len(response.data["results"]), 1)

        result = response.data["results"][0]

        required_fields = {
            "id",
            "user",
            "title",
            "image",
            "description",
            "created_at",
            "updated_at",
            "details",
            "min_price",
            "min_delivery_time",
            "user_details",
        }

        self.assertEqual(
            set(result.keys()),
            required_fields,
        )
        self.assertEqual(
            result["min_price"],
            "100.00",
        )
        self.assertEqual(
            result["min_delivery_time"],
            5,
        )
        self.assertEqual(
            result["user_details"]["username"],
            "python_business",
        )
        self.assertEqual(len(result["details"]), 3)
        self.assertIn("id", result["details"][0])
        self.assertIn("url", result["details"][0])

    def test_filter_by_creator(self):
        """Filter offers by their creator."""
        response = self.client.get(
            self.offer_list_url,
            {
                "creator_id": self.first_user.id,
            },
        )

        results = response.data["results"]

        self.assertEqual(len(results), 1)
        self.assertEqual(
            results[0]["id"],
            self.first_offer.id,
        )

    def test_filter_by_minimum_price(self):
        """Filter offers by their minimum price."""
        response = self.client.get(
            self.offer_list_url,
            {
                "min_price": "200.00",
            },
        )

        results = response.data["results"]

        self.assertEqual(len(results), 1)
        self.assertEqual(
            results[0]["id"],
            self.second_offer.id,
        )

    def test_filter_by_maximum_delivery_time(self):
        """Filter offers by their minimum delivery time."""
        response = self.client.get(
            self.offer_list_url,
            {
                "max_delivery_time": 7,
            },
        )

        results = response.data["results"]

        self.assertEqual(len(results), 1)
        self.assertEqual(
            results[0]["id"],
            self.first_offer.id,
        )

    def test_search_title_and_description(self):
        """Search in offer titles and descriptions."""
        response = self.client.get(
            self.offer_list_url,
            {
                "search": "Python",
            },
        )

        results = response.data["results"]

        self.assertEqual(len(results), 1)
        self.assertEqual(
            results[0]["id"],
            self.first_offer.id,
        )

    def test_order_offers_by_minimum_price(self):
        """Order offers by their calculated minimum price."""
        response = self.client.get(
            self.offer_list_url,
            {
                "ordering": "min_price",
            },
        )

        result_ids = [
            result["id"]
            for result in response.data["results"]
        ]

        self.assertEqual(
            result_ids,
            [
                self.first_offer.id,
                self.second_offer.id,
            ],
        )