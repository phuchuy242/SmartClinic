from rest_framework import serializers

from apps.clinics.models import DoctorProfile, DoctorSchedule, Specialty
from apps.clinics.services.schedule_service import ScheduleService


class SpecialtySerializer(serializers.ModelSerializer):
    class Meta:
        model = Specialty
        fields = ["id", "name", "description", "is_active"]


class DoctorProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source="user.full_name", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)
    phone = serializers.CharField(source="user.phone", read_only=True)
    specialty_name = serializers.CharField(source="specialty.name", read_only=True)

    class Meta:
        model = DoctorProfile
        fields = [
            "id",
            "user_id",
            "full_name",
            "email",
            "phone",
            "specialty",
            "specialty_name",
            "degree",
            "experience_years",
            "bio",
        ]


class CreateDoctorSerializer(serializers.Serializer):
    username = serializers.CharField()
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=6)
    full_name = serializers.CharField()
    phone = serializers.CharField(required=False, allow_blank=True)
    specialty = serializers.PrimaryKeyRelatedField(queryset=Specialty.objects.all())
    degree = serializers.CharField(required=False, allow_blank=True)
    experience_years = serializers.IntegerField(min_value=0, default=0)
    bio = serializers.CharField(required=False, allow_blank=True)

    def create(self, validated_data):
        return ScheduleService.create_doctor_with_profile(validated_data)


class DoctorScheduleSerializer(serializers.ModelSerializer):
    doctor_name = serializers.CharField(source="doctor.user.full_name", read_only=True)

    class Meta:
        model = DoctorSchedule
        fields = [
            "id",
            "doctor",
            "doctor_name",
            "work_date",
            "start_time",
            "end_time",
            "slot_duration",
            "is_available",
        ]

    def validate(self, attrs):
        if attrs["end_time"] <= attrs["start_time"]:
            raise serializers.ValidationError("Giờ kết thúc phải lớn hơn giờ bắt đầu.")
        return attrs
