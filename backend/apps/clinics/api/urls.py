from django.urls import path

from apps.clinics.api.views import (
    DoctorListCreateView,
    DoctorScheduleDetailView,
    DoctorScheduleListCreateView,
    DoctorSlotsView,
    SpecialtyDetailView,
    SpecialtyListCreateView,
)

urlpatterns = [
    path("specialties/", SpecialtyListCreateView.as_view(), name="specialty-list"),
    path("specialties/<int:pk>/", SpecialtyDetailView.as_view(), name="specialty-detail"),
    path("doctors/", DoctorListCreateView.as_view(), name="doctor-list"),
    path("doctors/<int:pk>/slots/", DoctorSlotsView.as_view(), name="doctor-slots"),
    path("schedules/", DoctorScheduleListCreateView.as_view(), name="schedule-list"),
    path("schedules/<int:pk>/", DoctorScheduleDetailView.as_view(), name="schedule-detail"),
]
