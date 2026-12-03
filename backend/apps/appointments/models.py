from django.db import models
from django.db.models import Q

from apps.clinics.models import DoctorProfile
from apps.users.models import User


class Appointment(models.Model):
    """Core appointment and medical examination record (FR-08 to FR-13)."""

    class Status(models.TextChoices):
        PENDING = "PENDING", "Chờ xác nhận"
        CONFIRMED = "CONFIRMED", "Đã xác nhận"
        CANCELLED = "CANCELLED", "Đã hủy"
        COMPLETED = "COMPLETED", "Đã hoàn thành"

    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name="appointments")
    doctor = models.ForeignKey(DoctorProfile, on_delete=models.CASCADE, related_name="appointments")
    created_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name="created_appointments")
    appointment_date = models.DateField()
    time_slot = models.TimeField()
    symptoms = models.TextField()
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.PENDING)
    cancel_reason = models.TextField(blank=True, null=True)
    diagnosis = models.TextField(blank=True, null=True)
    prescription = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "appointments"
        ordering = ["-appointment_date", "time_slot"]
        indexes = [
            models.Index(fields=["doctor", "appointment_date", "status"], name="idx_appt_doc_date_status"),
            models.Index(fields=["patient", "appointment_date"], name="idx_appt_patient_date"),
            models.Index(fields=["status"], name="idx_appt_status"),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["doctor", "appointment_date", "time_slot"],
                condition=~Q(status="CANCELLED"),
                name="uq_active_doctor_slot",
            )
        ]

    def __str__(self):
        return f"#{self.id} {self.patient.full_name} -> {self.doctor.user.full_name} ({self.appointment_date} {self.time_slot})"
