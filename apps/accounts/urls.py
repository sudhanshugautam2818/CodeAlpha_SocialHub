from django.urls import path

from . import views

app_name = "accounts"
urlpatterns = [
    path("login/", views.SocialHubLoginView.as_view(), name="login"),
    path("logout/", views.SocialHubLogoutView.as_view(), name="logout"),
    path("register/", views.register, name="register"),
    path("me/", views.account_redirect, name="me"),
]
