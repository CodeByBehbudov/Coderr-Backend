from django.contrib.auth import get_user_model
from django.db.models import Avg
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from offers_app.models import Offer
from reviews_app.models import Review


User = get_user_model()


class BaseInfoView(APIView):
    """Return public marketplace statistics."""

    permission_classes = [AllowAny]

    def get(self, request):
        """Return review, profile and offer statistics."""
        review_count = Review.objects.count()
        average_rating = Review.objects.aggregate(
            average=Avg("rating")
        )["average"]

        if average_rating is None:
            average_rating = 0.0
        else:
            average_rating = round(
                float(average_rating),
                1,
            )

        business_profile_count = User.objects.filter(
            type="business",
        ).count()

        offer_count = Offer.objects.count()

        return Response(
            {
                "review_count": review_count,
                "average_rating": average_rating,
                "business_profile_count": (
                    business_profile_count
                ),
                "offer_count": offer_count,
            }
        )