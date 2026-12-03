from rest_framework import serializers

from apps.appointments.models import Appointment
from apps.clinics.models import DoctorProfile
from apps.users.models import User


class AppointmentSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)
    patient_phone = serializers.CharField(source="patient.phone", read_only=True)
    doctor_name = serializers.CharField(source="doctor.user.full_name", read_only=True)
    doctor_degree = serializers.CharField(source="doctor.degree", read_only=True)
    specialty_name = serializers.CharField(source="doctor.specialty.name", read_only=True)

    class Meta:
        model = Appointment
        fields = [
            "id",
            "patient",
            "patient_name",
            "patient_phone",
            "doctor",
            "doctor_name",
            "doctor_degree",
            "specialty_name",
            "created_by",
            "appointment_date",
            "time_slot",
            "symptoms",
            "status",
            "cancel_reason",
            "diagnosis",
            "prescription",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_by", "status", "created_at", "updated_at"]


class CreateAppointmentSerializer(serializers.Serializer):
    patient = serializers.PrimaryKeyRelatedField(queryset=User.objects.filter(role=User.Role.PATIENT), required=False)
    doctor = serializers.PrimaryKeyRelatedField(queryset=DoctorProfile.objects.all())
    appointment_date = serializers.DateField()
    time_slot = serializers.TimeField()
    symptoms = serializers.CharField()


class CancelAppointmentSerializer(serializers.Serializer):
    cancel_reason = serializers.CharField(required=False, allow_blank=True, default="")


class CompleteAppointmentSerializer(serializers.Serializer):
    diagnosis = serializers.CharField()
    prescription = serializers.CharField(required=False, allow_blank=True, default="")
