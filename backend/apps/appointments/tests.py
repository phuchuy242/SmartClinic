from datetime import date, time, timedelta
from django.test import TestCase
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from apps.appointments.models import Appointment
from apps.clinics.models import DoctorProfile, DoctorSchedule, Specialty
from apps.users.models import User


class SmartClinicAPITestCase(TestCase):
    """Automated test suite covering RBAC, slot generation, booking, double-booking, and clinical workflow."""

    def setUp(self):
        self.client = APIClient()
        self.patient1 = User.objects.create_user(
            username="p1", email="p1@test.vn", password="password123",
            full_name="Patient One", role=User.Role.PATIENT
        )
        self.patient2 = User.objects.create_user(
            username="p2", email="p2@test.vn", password="password123",
            full_name="Patient Two", role=User.Role.PATIENT
        )
        self.receptionist = User.objects.create_user(
            username="rec1", email="rec1@test.vn", password="password123",
            full_name="Receptionist One", role=User.Role.RECEPTIONIST
        )
        self.admin = User.objects.create_user(
            username="adm1", email="adm1@test.vn", password="password123",
            full_name="Admin One", role=User.Role.ADMIN
        )
        doc_user = User.objects.create_user(
            username="doc1", email="doc1@test.vn", password="password123",
            full_name="Doctor One", role=User.Role.DOCTOR
        )
        self.specialty = Specialty.objects.create(name="Nội tổng quát")
        self.doctor = DoctorProfile.objects.create(user=doc_user, specialty=self.specialty, degree="BS.CKI")

        self.future_date = date.today() + timedelta(days=2)
        DoctorSchedule.objects.create(
            doctor=self.doctor,
            work_date=self.future_date,
            start_time=time(8, 0),
            end_time=time(10, 0),
            slot_duration=30,
        )

    def _auth(self, user):
        self.client.force_authenticate(user=user)

    def test_patient_register_and_login_jwt(self):
        res = self.client.post("/api/auth/register/", {
            "username": "newpatient",
            "email": "newp@test.vn",
            "password": "password123",
            "full_name": "New Patient",
        })
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertIn("access", res.data)

        login_res = self.client.post("/api/auth/login/", {
            "username": "newpatient",
            "password": "password123",
        })
        self.assertEqual(login_res.status_code, status.HTTP_200_OK)
        self.assertEqual(login_res.data["user"]["role"], User.Role.PATIENT)

    def test_available_slots_generation(self):
        res = self.client.get(f"/api/doctors/{self.doctor.id}/slots/?date={self.future_date.isoformat()}")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res.data["slots"]), 4)  # 08:00, 08:30, 09:00, 09:30

    def test_double_booking_returns_409_conflict(self):
        payload = {
            "doctor": self.doctor.id,
            "appointment_date": self.future_date.isoformat(),
            "time_slot": "08:30:00",
            "symptoms": "Đau đầu",
        }
        self._auth(self.patient1)
        res1 = self.client.post("/api/appointments/", payload, format="json")
        self.assertEqual(res1.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res1.data["status"], Appointment.Status.PENDING)

        # Second patient attempts to book the exact same slot -> 409 Conflict
        self._auth(self.patient2)
        res2 = self.client.post("/api/appointments/", payload, format="json")
        self.assertEqual(res2.status_code, status.HTTP_409_CONFLICT)

    def test_rbac_and_full_appointment_lifecycle(self):
        self._auth(self.patient1)
        create_res = self.client.post("/api/appointments/", {
            "doctor": self.doctor.id,
            "appointment_date": self.future_date.isoformat(),
            "time_slot": "09:00:00",
            "symptoms": "Sốt nhẹ",
        }, format="json")
        appt_id = create_res.data["id"]

        # Patient cannot confirm their own appointment (403 Forbidden)
        forbid_res = self.client.patch(f"/api/appointments/{appt_id}/confirm/")
        self.assertEqual(forbid_res.status_code, status.HTTP_403_FORBIDDEN)

        # Receptionist confirms (200 OK -> CONFIRMED)
        self._auth(self.receptionist)
        conf_res = self.client.patch(f"/api/appointments/{appt_id}/confirm/")
        self.assertEqual(conf_res.status_code, status.HTTP_200_OK)
        self.assertEqual(conf_res.data["status"], Appointment.Status.CONFIRMED)

        # Doctor completes with diagnosis & prescription (200 OK -> COMPLETED)
        self._auth(self.doctor.user)
        comp_res = self.client.patch(f"/api/appointments/{appt_id}/complete/", {
            "diagnosis": "Cảm cúm thông thường",
            "prescription": "Paracetamol 500mg",
        }, format="json")
        self.assertEqual(comp_res.status_code, status.HTTP_200_OK)
        self.assertEqual(comp_res.data["status"], Appointment.Status.COMPLETED)

        # Admin views dashboard stats (200 OK)
        self._auth(self.admin)
        stats_res = self.client.get("/api/dashboard/stats/")
        self.assertEqual(stats_res.status_code, status.HTTP_200_OK)
        self.assertEqual(stats_res.data["status_breakdown"]["COMPLETED"], 1)

    def test_patient_cannot_book_less_than_2_hours_in_advance(self):
        today = timezone.localdate()
        now_time = timezone.localtime(timezone.now())
        too_soon_dt = now_time + timedelta(minutes=30)
        if too_soon_dt.date() != today:
            return  # Skip near midnight edge case

        DoctorSchedule.objects.create(
            doctor=self.doctor,
            work_date=today,
            start_time=too_soon_dt.time().replace(second=0, microsecond=0),
            end_time=(too_soon_dt + timedelta(hours=1)).time().replace(second=0, microsecond=0),
            slot_duration=30,
        )
        self._auth(self.patient1)
        res = self.client.post("/api/appointments/", {
            "doctor": self.doctor.id,
            "appointment_date": today.isoformat(),
            "time_slot": too_soon_dt.strftime("%H:%M:00"),
            "symptoms": "Khám gấp",
        }, format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
