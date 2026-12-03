from django.db import models

from apps.users.models import User


class Specialty(models.Model):
    """Medical specialty catalog (FR-04)."""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "specialties"
        ordering = ["name"]

    def __str__(self):
        return self.name


class DoctorProfile(models.Model):
    """Extended professional profile for users with role=DOCTOR (FR-05)."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="doctor_profile")
    specialty = models.ForeignKey(Specialty, on_delete=models.PROTECT, related_name="doctors")
    degree = models.CharField(max_length=50, blank=True, null=True)
    experience_years = models.PositiveIntegerField(default=0)
    bio = models.TextField(blank=True, null=True)

    class Meta:
        db_table = "doctor_profiles"
        ordering = ["id"]

    def __str__(self):
        return f"{self.degree or 'BS'} {self.user.full_name} - {self.specialty.name}"


class DoctorSchedule(models.Model):
    """Doctor working shifts per date used to generate appointment slots (FR-06)."""
    doctor = models.ForeignKey(DoctorProfile, on_delete=models.CASCADE, related_name="schedules")
    work_date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    slot_duration = models.PositiveIntegerField(default=30)
    is_available = models.BooleanField(default=True)

    class Meta:
        db_table = "doctor_schedules"
        indexes = [
            models.Index(fields=["doctor", "work_date"], name="idx_schedule_doctor_date"),
        ]
        ordering = ["work_date", "start_time"]

    def __str__(self):
        return f"{self.doctor.user.full_name} | {self.work_date} {self.start_time}-{self.end_time}"
