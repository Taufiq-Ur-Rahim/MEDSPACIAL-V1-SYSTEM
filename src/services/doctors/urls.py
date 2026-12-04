from django.urls import path
from .views import (
    DoctorListView, DoctorDetailView, DoctorCreateView,
    DoctorUpdateView, DoctorDeleteView,
)

app_name = "doctors"

urlpatterns = [
    path("", DoctorListView.as_view(), name="doctor_list"),
    path("create/", DoctorCreateView.as_view(), name="doctor_create"),
    path("<int:pk>/", DoctorDetailView.as_view(), name="doctor_detail"),
    path("<int:pk>/update/", DoctorUpdateView.as_view(), name="doctor_update"),
    path("<int:pk>/delete/", DoctorDeleteView.as_view(), name="doctor_delete"),
]
