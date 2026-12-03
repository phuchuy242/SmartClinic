from django.db.models import Count

from apps.appointments.models import Appointment
from apps.clinics.models import DoctorProfile, Specialty
from apps.users.models import User


class ReportService:
    """Business logic for Admin dashboard statistics (FR-14)."""

    @staticmethod
    def get_dashboard_stats() -> dict:
        status_counts = {
            item["status"]: item["total"]
            for item in Appointment.objects.values("status").annotate(total=Count("id"))
        }

        by_specialty = list(
            Specialty.objects.annotate(total_appointments=Count("doctors__appointments"))
            .values("id", "name", "total_appointments")
            .order_by("-total_appointments")
        )

        by_doctor = list(
            DoctorProfile.objects.select_related("user", "specialty")
            .annotate(total_appointments=Count("appointments"))
            .values("id", "user__full_name", "specialty__name", "total_appointments")
            .order_by("-total_appointments")[:10]
        )

        return {
            "summary": {
                "total_patients": User.objects.filter(role=User.Role.PATIENT).count(),
                "total_doctors": DoctorProfile.objects.count(),
                "total_specialties": Specialty.objects.filter(is_active=True).count(),
                "total_appointments": Appointment.objects.count(),
            },
            "status_breakdown": {
                "PENDING": status_counts.get("PENDING", 0),
                "CONFIRMED": status_counts.get("CONFIRMED", 0),
                "CANCELLED": status_counts.get("CANCELLED", 0),
                "COMPLETED": status_counts.get("COMPLETED", 0),
            },
            "by_specialty": by_specialty,
            "by_doctor": by_doctor,
        }
