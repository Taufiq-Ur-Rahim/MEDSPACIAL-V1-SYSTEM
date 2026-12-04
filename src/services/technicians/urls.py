from django.urls import path
from .views import (
    TechnicianListView, TechnicianDetailView, TechnicianCreateView,
    TechnicianUpdateView, TechnicianDeleteView,
)

app_name = "technicians"

urlpatterns = [
    path("", TechnicianListView.as_view(), name="technician_list"),
    path("create/", TechnicianCreateView.as_view(), name="technician_create"),
    path("<int:pk>/", TechnicianDetailView.as_view(), name="technician_detail"),
    path("<int:pk>/update/", TechnicianUpdateView.as_view(), name="technician_update"),
    path("<int:pk>/delete/", TechnicianDeleteView.as_view(), name="technician_delete"),
]
