from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Represent a Coderr user with a specific account type."""

    class Type(models.TextChoices):
        """Define the available account types."""

        CUSTOMER = "customer", "Customer"
        BUSINESS = "business", "Business"

    type = models.CharField(
        max_length=20,
        choices=Type.choices,
    )

