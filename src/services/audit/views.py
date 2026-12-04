
from django.views.generic import DetailView, ListView

from .filters import AuditEventFilter
from .mixins import (
    GenericListViewMixin,
    GenericDetailViewMixin,
    GenericCreateViewMixin,
    GenericUpdateViewMixin,
    GenericDeleteViewMixin,
    AuditOrganizationAccessMixin
)
from .models import AuditEvent


class AuditEventListView(
    AuditOrganizationAccessMixin,
    GenericListViewMixin,
):
    model = AuditEvent
    template_name = "audit/audit_list.html"
    context_object_name = "events"
    paginate_by = 25

    def get_queryset(self):
        queryset = self.get_accessible_events()

        self.filter = AuditEventFilter(
            self.request.GET,
            queryset=queryset,
        )

        return self.filter.qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        queryset = self.get_accessible_events()

        context["filter_form"] = self.filter.form
        context["total_events"] = queryset.count()
        context["critical_events"] = queryset.filter(
            severity=AuditEvent.Severity.CRITICAL
        ).count()
        context["warning_events"] = queryset.filter(
            severity=AuditEvent.Severity.WARNING
        ).count()

        return context


class AuditEventDetailView(
    AuditOrganizationAccessMixin,
    GenericDetailViewMixin,
):
    model = AuditEvent
    template_name = "audit/audit_detail.html"
    context_object_name = "event"

    def get_queryset(self):
        return self.get_accessible_events()
