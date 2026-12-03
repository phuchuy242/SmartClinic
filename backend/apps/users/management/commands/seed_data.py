from datetime import date, time, timedelta
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.appointments.models import Appointment
from apps.clinics.models import DoctorProfile, DoctorSchedule, Specialty
from apps.users.models import User


class Command(BaseCommand):
    help = "Seed initial demo data for SmartClinic (idempotent)"

    def handle(self, *args, **options):
        if User.objects.filter(username="admin").exists():
            self.stdout.write(self.style.SUCCESS("Seed data already exists."))
            return

        with transaction.atomic():
            # 1. Admin & Receptionist
            admin = User.objects.create_superuser(
                username="admin", email="admin@smartclinic.vn", password="password123",
                full_name="Trần Ngọc Phúc Huy (Admin)", phone="0901000001", role=User.Role.ADMIN
            )
            receptionist = User.objects.create_user(
                username="letan", email="letan@smartclinic.vn", password="password123",
                full_name="Nguyễn Thị Lan (Lễ tân)", phone="0901000002", role=User.Role.RECEPTIONIST
            )

            # 2. Patients
            patient1 = User.objects.create_user(
                username="benhnhan1", email="patient1@smartclinic.vn", password="password123",
                full_name="Lê Văn An", phone="0902000001", role=User.Role.PATIENT,
                gender=User.Gender.MALE, allergy_note="Dị ứng Penicillin"
            )
            patient2 = User.objects.create_user(
                username="benhnhan2", email="patient2@smartclinic.vn", password="password123",
                full_name="Phạm Thị Bình", phone="0902000002", role=User.Role.PATIENT,
                gender=User.Gender.FEMALE
            )

            # 3. Specialties
            noi = Specialty.objects.create(name="Nội tổng quát", description="Khám và điều trị các bệnh lý nội khoa tổng quát")
            nhi = Specialty.objects.create(name="Nhi khoa", description="Chăm sóc sức khỏe trẻ em và sơ sinh")
            rhm = Specialty.objects.create(name="Răng Hàm Mặt", description="Khám nha khoa, điều trị răng hàm mặt")

            # 4. Doctors
            doctors_info = [
                ("bacsi1", "bs1@smartclinic.vn", "BS. Nguyễn Minh Tuấn", noi, "BS.CKI", 8),
                ("bacsi2", "bs2@smartclinic.vn", "ThS. Trần Thu Hà", nhi, "ThS.BS", 6),
                ("bacsi3", "bs3@smartclinic.vn", "BS. Lê Hoàng Nam", rhm, "BS.CKII", 12),
            ]
            doctor_profiles = []
            for uname, mail, fname, spec, deg, exp in doctors_info:
                u = User.objects.create_user(
                    username=uname, email=mail, password="password123",
                    full_name=fname, phone="0903000000", role=User.Role.DOCTOR
                )
                dp = DoctorProfile.objects.create(
                    user=u, specialty=spec, degree=deg, experience_years=exp,
                    bio=f"Bác sĩ chuyên khoa {spec.name} với {exp} năm kinh nghiệm."
                )
                doctor_profiles.append(dp)

            # 5. Schedules for next 7 days
            today = date.today()
            for dp in doctor_profiles:
                for offset in range(0, 7):
                    d = today + timedelta(days=offset)
                    DoctorSchedule.objects.create(
                        doctor=dp, work_date=d, start_time=time(8, 0), end_time=time(11, 30), slot_duration=30
                    )
                    DoctorSchedule.objects.create(
                        doctor=dp, work_date=d, start_time=time(13, 30), end_time=time(17, 0), slot_duration=30
                    )

            # 6. Sample Appointments
            tomorrow = today + timedelta(days=1)
            Appointment.objects.create(
                patient=patient1, doctor=doctor_profiles[0], created_by=patient1,
                appointment_date=tomorrow, time_slot=time(8, 30),
                symptoms="Đau đầu, sốt nhẹ 2 ngày nay", status=Appointment.Status.PENDING
            )
            Appointment.objects.create(
                patient=patient2, doctor=doctor_profiles[1], created_by=receptionist,
                appointment_date=tomorrow, time_slot=time(9, 0),
                symptoms="Bé ho nhiều vào ban đêm", status=Appointment.Status.CONFIRMED
            )
            Appointment.objects.create(
                patient=patient1, doctor=doctor_profiles[2], created_by=patient1,
                appointment_date=today, time_slot=time(8, 0),
                symptoms="Đau răng hàm dưới bên phải", status=Appointment.Status.COMPLETED,
                diagnosis="Viêm tủy răng số 46", prescription="Amoxicillin 500mg, Paracetamol 500mg"
            )

        self.stdout.write(self.style.SUCCESS("Seeded SmartClinic demo data successfully!"))
