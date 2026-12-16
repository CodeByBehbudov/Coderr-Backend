from django.contrib import admin

from offers_app.models import Offer, OfferDetail


class OfferDetailInline(admin.TabularInline):
    """Display offer packages inside an offer."""

    model = OfferDetail
    extra = 0


@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    """Configure offers in the Django admin interface."""

    list_display = [
        "id",
        "title",
        "user",
        "created_at",
        "updated_at",
    ]
    search_fields = [
        "title",
        "description",
        "user__username",
    ]
    list_filter = [
        "created_at",
        "updated_at",
    ]
    inlines = [
        OfferDetailInline,
    ]


@admin.register(OfferDetail)
class OfferDetailAdmin(admin.ModelAdmin):
    """Configure offer packages in the admin interface."""

    list_display = [
        "id",
        "title",
        "offer",
        "offer_type",
        "price",
        "delivery_time_in_days",
    ]
    search_fields = [
        "title",
        "offer__title",
        "offer__user__username",
    ]
    list_filter = [
        "offer_type",
        "delivery_time_in_days",
    ]