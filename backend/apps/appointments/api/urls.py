from django.urls import path

from apps.appointments.api.views import (
    AppointmentListCreateView,
    CancelAppointmentView,
    CompleteAppointmentView,
    ConfirmAppointmentView,
    DashboardStatsView,
    MyAppointmentsView,
)

urlpatterns = [
    path("appointments/", AppointmentListCreateView.as_view(), name="appointment-list-create"),
    path("appointments/my/", MyAppointmentsView.as_view(), name="appointment-my"),
    path("appointments/<int:pk>/confirm/", ConfirmAppointmentView.as_view(), name="appointment-confirm"),
    path("appointments/<int:pk>/cancel/", CancelAppointmentView.as_view(), name="appointment-cancel"),
    path("appointments/<int:pk>/complete/", CompleteAppointmentView.as_view(), name="appointment-complete"),
    path("dashboard/stats/", DashboardStatsView.as_view(), name="dashboard-stats"),
]
