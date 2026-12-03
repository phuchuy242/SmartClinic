from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from apps.users.api.views import AdminUserListCreateView, LoginView, ProfileView, RegisterView

urlpatterns = [
    path("register/", RegisterView.as_view(), name="auth-register"),
    path("login/", LoginView.as_view(), name="auth-login"),
    path("refresh/", TokenRefreshView.as_view(), name="auth-refresh"),
    path("me/", ProfileView.as_view(), name="auth-me"),
    path("users/", AdminUserListCreateView.as_view(), name="admin-users"),
]
