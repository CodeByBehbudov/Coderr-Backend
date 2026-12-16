from django.urls import path

from .views import UserLoginView, UserRegistrationView


urlpatterns = [
    path(
        "registration/",
        UserRegistrationView.as_view(),
        name="registration",
    ),
    path(
        "login/",
        UserLoginView.as_view(),
        name="login",
    ),
]
