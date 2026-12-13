from django.urls import path
from . import views

urlpatterns = [
    path("login/", views.login_view, name="login"),
    path("first-login/", views.first_login_otp_view, name="first_login_otp"),
    path("logout/", views.logout_view, name="logout"),
]
