from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.users.api.serializers import (
    AdminCreateUserSerializer,
    LoginSerializer,
    RegisterSerializer,
    UserSerializer,
)
from apps.users.models import User
from apps.users.services.auth_service import AuthService, role_permission


class RegisterView(APIView):
    """FR-01: Patient self-registration."""
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = AuthService.register_patient(serializer.validated_data)
        tokens = AuthService.generate_tokens_for_user(user)
        return Response(
            {"user": UserSerializer(user).data, **tokens},
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    """FR-02: JWT login for all 4 actors."""
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        tokens = AuthService.generate_tokens_for_user(user)
        return Response({"user": UserSerializer(user).data, **tokens})


class ProfileView(generics.RetrieveUpdateAPIView):
    """FR-03: View and update own profile."""
    permission_classes = [IsAuthenticated]
    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user


class AdminUserListCreateView(generics.ListCreateAPIView):
    """Admin/Receptionist user listing and creation."""
    queryset = User.objects.all()

    def get_permissions(self):
        if self.request.method == "GET":
            return [role_permission(User.Role.ADMIN, User.Role.RECEPTIONIST)()]
        return [role_permission(User.Role.ADMIN)()]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return AdminCreateUserSerializer
        return UserSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        role = self.request.query_params.get("role")
        if role:
            qs = qs.filter(role=role)
        return qs
