import django_filters
from django.db.models import Q

from .models import Report


class ReportFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(
        method="filter_search",
        label="Search",
    )

    status = django_filters.ChoiceFilter(
        choices=Report.Status.choices,
    )

    class Meta:
        model = Report
        fields = ["status"]

    def filter_search(self, queryset, name, value):
        value = (value or "").strip()

        if not value:
            return queryset

        return queryset.filter(
            Q(report_number__icontains=value)
            | Q(study__accession_number__icontains=value)
            | Q(study__patient__patient_number__icontains=value)
            | Q(study__patient__first_name__icontains=value)
            | Q(study__patient__last_name__icontains=value)
            | Q(study__study_description__icontains=value)
        )