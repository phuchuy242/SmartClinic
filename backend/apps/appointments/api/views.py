from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.appointments.api.serializers import (
    AppointmentSerializer,
    CancelAppointmentSerializer,
    CompleteAppointmentSerializer,
    CreateAppointmentSerializer,
)
from apps.appointments.models import Appointment
from apps.appointments.services.appointment_service import AppointmentService, SlotConflictError
from apps.appointments.services.report_service import ReportService
from apps.users.models import User
from apps.users.services.auth_service import role_permission


class AppointmentListCreateView(generics.ListCreateAPIView):
    """FR-08, FR-10, FR-11, FR-12: List appointments by role or book a new one."""
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return CreateAppointmentSerializer
        return AppointmentSerializer

    def get_queryset(self):
        user = self.request.user
        qs = Appointment.objects.select_related("patient", "doctor__user", "doctor__specialty").all()
        if user.role == User.Role.PATIENT:
            qs = qs.filter(patient=user)
        elif user.role == User.Role.DOCTOR and hasattr(user, "doctor_profile"):
            qs = qs.filter(doctor=user.doctor_profile).exclude(status=Appointment.Status.CANCELLED)

        status_filter = self.request.query_params.get("status")
        if status_filter:
            qs = qs.filter(status=status_filter)
        date_filter = self.request.query_params.get("date")
        if date_filter:
            qs = qs.filter(appointment_date=date_filter)
        return qs

    def create(self, request, *args, **kwargs):
        serializer = CreateAppointmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            appt = AppointmentService.create_appointment(request.user, serializer.validated_data)
        except SlotConflictError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_409_CONFLICT)
        return Response(AppointmentSerializer(appt).data, status=status.HTTP_201_CREATED)


class MyAppointmentsView(generics.ListAPIView):
    """FR-09: Patient views their own appointments & medical records."""
    permission_classes = [role_permission(User.Role.PATIENT)]
    serializer_class = AppointmentSerializer

    def get_queryset(self):
        return (
            Appointment.objects.select_related("patient", "doctor__user", "doctor__specialty")
            .filter(patient=self.request.user)
        )


class ConfirmAppointmentView(APIView):
    """FR-10: Receptionist confirms a PENDING appointment."""
    permission_classes = [role_permission(User.Role.RECEPTIONIST, User.Role.ADMIN)]

    def patch(self, request, pk):
        appt = get_object_or_404(Appointment, pk=pk)
        try:
            appt = AppointmentService.confirm_appointment(appt)
        except SlotConflictError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_409_CONFLICT)
        return Response(AppointmentSerializer(appt).data)


class CancelAppointmentView(APIView):
    """FR-09 / FR-10: Patient or Receptionist cancels an appointment."""
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        appt = get_object_or_404(Appointment, pk=pk)
        serializer = CancelAppointmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        appt = AppointmentService.cancel_appointment(
            appt, request.user, serializer.validated_data.get("cancel_reason", "")
        )
        return Response(AppointmentSerializer(appt).data)


class CompleteAppointmentView(APIView):
    """FR-13: Doctor records diagnosis/prescription and completes examination."""
    permission_classes = [role_permission(User.Role.DOCTOR)]

    def patch(self, request, pk):
        appt = get_object_or_404(Appointment, pk=pk)
        serializer = CompleteAppointmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        appt = AppointmentService.complete_appointment(
            appt,
            request.user,
            serializer.validated_data["diagnosis"],
            serializer.validated_data.get("prescription", ""),
        )
        return Response(AppointmentSerializer(appt).data)


class DashboardStatsView(APIView):
    """FR-14: Admin dashboard statistics."""
    permission_classes = [role_permission(User.Role.ADMIN)]

    def get(self, request):
        return Response(ReportService.get_dashboard_stats())
