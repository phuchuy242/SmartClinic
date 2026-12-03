from datetime import datetime, timedelta
from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied, ValidationError

from apps.appointments.models import Appointment
from apps.clinics.models import DoctorProfile, DoctorSchedule
from apps.users.models import User


class SlotConflictError(Exception):
    """Raised when a slot is already booked (HTTP 409 Conflict)."""
    pass


class AppointmentService:
    """Business logic for booking, confirming, cancelling, and completing appointments."""

    @staticmethod
    def create_appointment(actor: User, data: dict) -> Appointment:
        doctor: DoctorProfile = data["doctor"]
        appt_date = data["appointment_date"]
        time_slot = data["time_slot"]
        patient: User = data.get("patient") or actor

        if actor.role == User.Role.PATIENT:
            patient = actor
            appt_dt = timezone.make_aware(
                datetime.combine(appt_date, time_slot),
                timezone.get_current_timezone(),
            )
            if appt_dt < timezone.localtime(timezone.now()) + timedelta(hours=2):
                raise ValidationError("Bệnh nhân phải đặt lịch trước thời điểm khám tối thiểu 2 giờ (BC-02).")

        has_schedule = DoctorSchedule.objects.filter(
            doctor=doctor,
            work_date=appt_date,
            is_available=True,
            start_time__lte=time_slot,
            end_time__gt=time_slot,
        ).exists()
        if not has_schedule:
            raise ValidationError("Bác sĩ không có lịch làm việc ở khung giờ này.")

        try:
            with transaction.atomic():
                # Lock existing active appointments for this doctor/date/slot to prevent race conditions
                conflict = (
                    Appointment.objects.select_for_update()
                    .filter(doctor=doctor, appointment_date=appt_date, time_slot=time_slot)
                    .exclude(status=Appointment.Status.CANCELLED)
                    .exists()
                )
                if conflict:
                    raise SlotConflictError("Khung giờ này đã được đặt, vui lòng chọn giờ khác.")

                initial_status = (
                    Appointment.Status.CONFIRMED
                    if actor.role == User.Role.RECEPTIONIST
                    else Appointment.Status.PENDING
                )
                return Appointment.objects.create(
                    patient=patient,
                    doctor=doctor,
                    created_by=actor,
                    appointment_date=appt_date,
                    time_slot=time_slot,
                    symptoms=data["symptoms"],
                    status=initial_status,
                )
        except IntegrityError:
            raise SlotConflictError("Khung giờ này đã được đặt, vui lòng chọn giờ khác.")

    @staticmethod
    def confirm_appointment(appointment: Appointment) -> Appointment:
        if appointment.status != Appointment.Status.PENDING:
            raise ValidationError("Chỉ có thể xác nhận lịch hẹn đang ở trạng thái PENDING.")

        with transaction.atomic():
            conflict = (
                Appointment.objects.select_for_update()
                .filter(
                    doctor=appointment.doctor,
                    appointment_date=appointment.appointment_date,
                    time_slot=appointment.time_slot,
                    status=Appointment.Status.CONFIRMED,
                )
                .exclude(pk=appointment.pk)
                .exists()
            )
            if conflict:
                raise SlotConflictError("Bác sĩ đã có lịch CONFIRMED khác ở khung giờ này (BC-01).")

            appointment.status = Appointment.Status.CONFIRMED
            appointment.save(update_fields=["status", "updated_at"])
        return appointment

    @staticmethod
    def cancel_appointment(appointment: Appointment, actor: User, reason: str = "") -> Appointment:
        if appointment.status in (Appointment.Status.CANCELLED, Appointment.Status.COMPLETED):
            raise ValidationError("Không thể hủy lịch hẹn đã hủy hoặc đã hoàn thành.")

        if actor.role == User.Role.PATIENT:
            if appointment.patient_id != actor.id:
                raise PermissionDenied("Bạn không có quyền hủy lịch hẹn của người khác.")
            appt_dt = timezone.make_aware(
                datetime.combine(appointment.appointment_date, appointment.time_slot),
                timezone.get_current_timezone(),
            )
            if appointment.status != Appointment.Status.PENDING and appt_dt < timezone.localtime(timezone.now()) + timedelta(hours=4):
                raise ValidationError("Chỉ được hủy lịch đã xác nhận trước giờ khám ít nhất 4 giờ (BC-02).")
        elif actor.role not in (User.Role.RECEPTIONIST, User.Role.ADMIN):
            raise PermissionDenied("Bạn không có quyền hủy lịch hẹn này.")

        appointment.status = Appointment.Status.CANCELLED
        appointment.cancel_reason = reason or "Người dùng hủy lịch"
        appointment.save(update_fields=["status", "cancel_reason", "updated_at"])
        return appointment

    @staticmethod
    def complete_appointment(appointment: Appointment, actor: User, diagnosis: str, prescription: str) -> Appointment:
        if actor.role != User.Role.DOCTOR or not hasattr(actor, "doctor_profile"):
            raise PermissionDenied("Chỉ bác sĩ phụ trách mới được cập nhật kết quả khám.")
        if appointment.doctor_id != actor.doctor_profile.id:
            raise PermissionDenied("Bạn không phải bác sĩ phụ trách ca khám này.")
        if appointment.status != Appointment.Status.CONFIRMED:
            raise ValidationError("Chỉ có thể hoàn thành lịch hẹn đã được xác nhận (CONFIRMED).")

        appointment.diagnosis = diagnosis
        appointment.prescription = prescription
        appointment.status = Appointment.Status.COMPLETED
        appointment.save(update_fields=["diagnosis", "prescription", "status", "updated_at"])
        return appointment
