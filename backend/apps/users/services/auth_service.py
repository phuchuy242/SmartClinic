from rest_framework.permissions import BasePermission
from rest_framework_simplejwt.tokens import RefreshToken

from apps.users.models import User


class HasRole(BasePermission):
    """RBAC permission checking user role against view.allowed_roles."""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        allowed = getattr(view, "allowed_roles", None)
        if not allowed:
            return True
        return request.user.role in allowed


def role_permission(*roles):
    """Factory creating a DRF permission class for specific roles."""
    class RolePermission(BasePermission):
        def has_permission(self, request, view):
            return bool(
                request.user
                and request.user.is_authenticated
                and request.user.role in roles
            )
    return RolePermission


class AuthService:
    """Business logic for registration, JWT issuance, and user management."""

    @staticmethod
    def register_patient(validated_data: dict) -> User:
        password = validated_data.pop("password")
        validated_data["role"] = User.Role.PATIENT
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user

    @staticmethod
    def generate_tokens_for_user(user: User) -> dict:
        refresh = RefreshToken.for_user(user)
        refresh["role"] = user.role
        refresh["full_name"] = user.full_name
        return {
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        }
