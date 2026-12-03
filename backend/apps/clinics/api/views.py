from datetime import datetime
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.clinics.api.serializers import (
    CreateDoctorSerializer,
    DoctorProfileSerializer,
    DoctorScheduleSerializer,
    SpecialtySerializer,
)
from apps.clinics.models import DoctorProfile, DoctorSchedule, Specialty
from apps.clinics.services.schedule_service import ScheduleService
from apps.users.models import User
from apps.users.services.auth_service import role_permission


class SpecialtyListCreateView(generics.ListCreateAPIView):
    serializer_class = SpecialtySerializer

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [role_permission(User.Role.ADMIN)()]

    def get_queryset(self):
        qs = Specialty.objects.all()
        if self.request.query_params.get("active_only") == "true":
            qs = qs.filter(is_active=True)
        return qs


class SpecialtyDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Specialty.objects.all()
    serializer_class = SpecialtySerializer
    permission_classes = [role_permission(User.Role.ADMIN)]


class DoctorListCreateView(generics.ListCreateAPIView):
    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [role_permission(User.Role.ADMIN)()]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return CreateDoctorSerializer
        return DoctorProfileSerializer

    def get_queryset(self):
        qs = DoctorProfile.objects.select_related("user", "specialty").all()
        specialty_id = self.request.query_params.get("specialty")
        if specialty_id:
            qs = qs.filter(specialty_id=specialty_id)
        return qs

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        doctor = serializer.save()
        return Response(DoctorProfileSerializer(doctor).data, status=status.HTTP_201_CREATED)


class DoctorSlotsView(APIView):
    """FR-07: Query available 30-min slots for a doctor on a given date."""
    permission_classes = [AllowAny]

    def get(self, request, pk):
        date_str = request.query_params.get("date")
        if not date_str:
            return Response({"detail": "Vui lòng truyền tham số date (YYYY-MM-DD)."}, status=400)
        try:
            target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            return Response({"detail": "Định dạng ngày không hợp lệ (YYYY-MM-DD)."}, status=400)

        slots = ScheduleService.get_available_slots(pk, target_date)
        return Response({"doctor_id": pk, "date": date_str, "slots": slots})


class DoctorScheduleListCreateView(generics.ListCreateAPIView):
    serializer_class = DoctorScheduleSerializer

    def get_permissions(self):
        if self.request.method == "GET":
            return [IsAuthenticated()]
        return [role_permission(User.Role.ADMIN, User.Role.DOCTOR)()]

    def get_queryset(self):
        qs = DoctorSchedule.objects.select_related("doctor__user").all()
        doctor_id = self.request.query_params.get("doctor")
        if doctor_id:
            qs = qs.filter(doctor_id=doctor_id)
        elif self.request.user.role == User.Role.DOCTOR and hasattr(self.request.user, "doctor_profile"):
            qs = qs.filter(doctor=self.request.user.doctor_profile)
        return qs


class DoctorScheduleDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = DoctorSchedule.objects.all()
    serializer_class = DoctorScheduleSerializer
    permission_classes = [role_permission(User.Role.ADMIN, User.Role.DOCTOR)]
