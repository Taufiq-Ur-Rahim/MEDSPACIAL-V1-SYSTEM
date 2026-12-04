from django.urls import path

from .views import (
    ReportListView,
    ReportDetailView,
    ReportCreateView,
    ReportUpdateView,
    ReportFinalizeView,
    ReportAddendumCreateView,
)

app_name = "reports"

urlpatterns = [
    path("reports/", ReportListView.as_view(), name="report_list"),
    path("reports/create/", ReportCreateView.as_view(), name="report_create"),
    path("reports/<int:pk>/", ReportDetailView.as_view(), name="report_detail"),
    path(
        "reports/<int:pk>/update/",
        ReportUpdateView.as_view(),
        name="report_update",
    ),
    path(
        "reports/<int:pk>/finalize/",
        ReportFinalizeView.as_view(),
        name="report_finalize",
    ),
    path(
        "reports/<int:pk>/addendum/",
        ReportAddendumCreateView.as_view(),
        name="report_addendum",
    ),
]