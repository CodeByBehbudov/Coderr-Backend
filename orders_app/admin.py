from django.contrib import admin

from orders_app.models import Order


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Configure orders in the Django admin interface."""

    list_display = [
        "id",
        "title",
        "customer_user",
        "business_user",
        "offer_type",
        "status",
        "price",
        "created_at",
    ]
    search_fields = [
        "title",
        "customer_user__username",
        "business_user__username",
    ]
    list_filter = [
        "status",
        "offer_type",
        "created_at",
    ]
    readonly_fields = [
        "created_at",
        "updated_at",
    ]