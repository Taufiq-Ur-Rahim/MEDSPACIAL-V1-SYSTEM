
from django.urls import path

from .views import (
    PatientListView,
    PatientDetailView,
    PatientCreateView,
    PatientUpdateView,
    PatientDeleteView,
)

app_name = "patients"

urlpatterns = [
    path(
        "patients/",
        PatientListView.as_view(),
        name="patient_list",
    ),
    path(
        "patients/create/",
        PatientCreateView.as_view(),
        name="patient_create",
    ),
    path(
        "patients/<str:pk>/",
        PatientDetailView.as_view(),
        name="patient_detail",
    ),
    path(
        "patients/<str:pk>/update/",
        PatientUpdateView.as_view(),
        name="patient_update",
    ),
    path(
        "patients/<str:pk>/delete/",
        PatientDeleteView.as_view(),
        name="patient_delete",
    ),
]
