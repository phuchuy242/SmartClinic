import os
from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path


def health_check(request):
    """Health check endpoint exposing which backend server handled the request."""
    return JsonResponse({
        "status": "ok",
        "service": "smartclinic-backend",
        "server": os.environ.get("SERVER_NAME", "backend-local"),
    })


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", health_check, name="health-check"),
    path("api/auth/", include("apps.users.api.urls")),
    path("api/", include("apps.clinics.api.urls")),
    path("api/", include("apps.appointments.api.urls")),
]
