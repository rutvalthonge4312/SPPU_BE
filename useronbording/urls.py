from django.urls import path
from . import views

urlpatterns = [
    path("user/signup/", views.signup_view, name="user_signup"),
    path("user/login/", views.login_view, name="user_login"),
    path("user/logout/", views.logout_view, name="user_logout"),
    path("user/profile/", views.user_profile_view, name="user_profile"),
    path("user/onboarding/", views.onboarding_view, name="user_onboarding"),
]
