from django.urls import path
from .views import (
    DoctorListView, DoctorDetailView, DoctorCreateView,
    DoctorUpdateView, DoctorDeleteView,
)

app_name = "doctors"

urlpatterns = [
    path("doctor/", DoctorListView.as_view(), name="doctor_list"),
    path("doctor/create/", DoctorCreateView.as_view(), name="doctor_create"),
    path("doctor/<int:pk>/", DoctorDetailView.as_view(), name="doctor_detail"),
    path("doctor/<int:pk>/update/", DoctorUpdateView.as_view(), name="doctor_update"),
    path("doctor/<int:pk>/delete/", DoctorDeleteView.as_view(), name="doctor_delete"),
]
