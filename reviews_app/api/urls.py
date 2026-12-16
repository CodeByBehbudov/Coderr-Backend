from django.urls import path

from reviews_app.api.views import (
    ReviewListCreateView,
    ReviewUpdateDeleteView,
)


urlpatterns = [
    path(
        "reviews/",
        ReviewListCreateView.as_view(),
        name="review-list",
    ),
    path(
        "reviews/<int:pk>/",
        ReviewUpdateDeleteView.as_view(),
        name="review-detail",
    ),
]