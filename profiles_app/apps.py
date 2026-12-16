from django.apps import AppConfig


class ProfilesAppConfig(AppConfig):
    """Configure the profiles application."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "profiles_app"

    def ready(self):
        """Register profile signals."""
        from . import signals
