
from django.urls import path

from .views import (
    AuditEventListView,
    AuditEventDetailView,
)

app_name = "audit"

urlpatterns = [
    path(
        "audit/",
        AuditEventListView.as_view(),
        name="audit_list",
    ),
    path(
        "audit/<str:pk>/",
        AuditEventDetailView.as_view(),
        name="audit_detail",
    ),
]
