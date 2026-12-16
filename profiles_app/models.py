from django.conf import settings
from django.db import models


class Profile(models.Model):
    """Store additional profile information for a Coderr user."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    file = models.ImageField(
        upload_to="profiles/",
        blank=True,
    )
    location = models.CharField(max_length=255, blank=True)
    tel = models.CharField(max_length=50, blank=True)
    description = models.TextField(blank=True)
    working_hours = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        """Return the username associated with the profile."""
        return self.user.username
