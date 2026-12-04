from django.urls import path
from .views import (
    TechnicianListView, TechnicianDetailView, TechnicianCreateView,
    TechnicianUpdateView, TechnicianDeleteView,
)

app_name = "technicians"

urlpatterns = [
    path("technician/", TechnicianListView.as_view(), name="technician_list"),
    path("technician/create/", TechnicianCreateView.as_view(), name="technician_create"),
    path("technician/<int:pk>/", TechnicianDetailView.as_view(), name="technician_detail"),
    path("technician/<int:pk>/update/", TechnicianUpdateView.as_view(), name="technician_update"),
    path("technician/<int:pk>/delete/", TechnicianDeleteView.as_view(), name="technician_delete"),
]
