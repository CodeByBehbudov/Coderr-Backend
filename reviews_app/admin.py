from django.contrib import admin

from reviews_app.models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    """Configure reviews in the Django admin interface."""

    list_display = [
        "id",
        "business_user",
        "reviewer",
        "rating",
        "created_at",
        "updated_at",
    ]
    search_fields = [
        "description",
        "business_user__username",
        "reviewer__username",
    ]
    list_filter = [
        "rating",
        "created_at",
        "updated_at",
    ]
    readonly_fields = [
        "created_at",
        "updated_at",
    ]