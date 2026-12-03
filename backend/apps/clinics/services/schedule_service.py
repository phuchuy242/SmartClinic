from datetime import datetime, timedelta
from django.utils import timezone

from apps.clinics.models import DoctorProfile, DoctorSchedule


class ScheduleService:
    """Business logic for generating and querying available 30-min slots."""

    @staticmethod
    def get_available_slots(doctor_id: int, target_date) -> list[dict]:
        schedules = DoctorSchedule.objects.filter(
            doctor_id=doctor_id,
            work_date=target_date,
            is_available=True,
        ).order_by("start_time")

        if not schedules.exists():
            return []

        # Import here to avoid circular dependency between clinics and appointments
        from apps.appointments.models import Appointment

        booked_times = set(
            Appointment.objects.filter(
                doctor_id=doctor_id,
                appointment_date=target_date,
            )
            .exclude(status=Appointment.Status.CANCELLED)
            .values_list("time_slot", flat=True)
        )

        now = timezone.localtime(timezone.now())
        min_booking_dt = now + timedelta(hours=2)  # BC-02: at least 2 hours in advance

        slots = []
        seen = set()
        for sched in schedules:
            current_dt = datetime.combine(target_date, sched.start_time)
            end_dt = datetime.combine(target_date, sched.end_time)
            step = timedelta(minutes=sched.slot_duration)

            while current_dt + step <= end_dt:
                slot_time = current_dt.time()
                if slot_time not in seen:
                    seen.add(slot_time)
                    aware_slot_dt = timezone.make_aware(current_dt, timezone.get_current_timezone())
                    is_booked = slot_time in booked_times
                    is_too_soon = aware_slot_dt < min_booking_dt
                    slots.append({
                        "time": slot_time.strftime("%H:%M:%S"),
                        "label": slot_time.strftime("%H:%M"),
                        "available": not is_booked and not is_too_soon,
                        "reason": "Đã được đặt" if is_booked else ("Quá sát giờ (<2h)" if is_too_soon else None),
                    })
                current_dt += step

        return slots

    @staticmethod
    def create_doctor_with_profile(validated_data: dict) -> DoctorProfile:
        from apps.users.models import User

        user_data = {
            "username": validated_data.pop("username"),
            "email": validated_data.pop("email"),
            "full_name": validated_data.pop("full_name"),
            "phone": validated_data.pop("phone", ""),
            "role": User.Role.DOCTOR,
        }
        password = validated_data.pop("password")
        user = User(**user_data)
        user.set_password(password)
        user.save()
        return DoctorProfile.objects.create(user=user, **validated_data)
