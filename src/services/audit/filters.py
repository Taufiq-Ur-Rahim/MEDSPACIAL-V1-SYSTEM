
import django_filters
from django.db.models import Q

from .models import AuditEvent


class AuditEventFilter(django_filters.FilterSet):

    search = django_filters.CharFilter(
        method="filter_search",
        label="Search",
    )

    action = django_filters.ChoiceFilter(
        choices=AuditEvent.Action.choices,
    )

    severity = django_filters.ChoiceFilter(
        choices=AuditEvent.Severity.choices,
    )

    event_type = django_filters.CharFilter(
        lookup_expr="icontains",
    )

    date_from = django_filters.DateFilter(
        field_name="created_at",
        lookup_expr="date__gte",
    )

    date_to = django_filters.DateFilter(
        field_name="created_at",
        lookup_expr="date__lte",
    )

    class Meta:
        model = AuditEvent
        fields = [
            "action",
            "severity",
            "event_type",
            "date_from",
            "date_to",
        ]

    def filter_search(self, queryset, name, value):
        value = (value or "").strip()

        if not value:
            return queryset

        return queryset.filter(
            Q(event_type__icontains=value)
            | Q(description__icontains=value)
            | Q(object_id__icontains=value)
            | Q(actor__username__icontains=value)
            | Q(actor__email__icontains=value)
            | Q(request_id__icontains=value)
        )
