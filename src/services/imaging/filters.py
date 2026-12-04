import django_filters
from django.db.models import Q

from .models import ImagingSeries


class ImagingSeriesFilter(django_filters.FilterSet):

    search = django_filters.CharFilter(
        method="filter_search",
        label="Search",
    )

    modality = django_filters.ChoiceFilter(
        choices=[
            ("CT", "CT"),
            ("MR", "MRI"),
            ("CR", "Computed Radiography"),
            ("DX", "Digital Radiography"),
            ("US", "Ultrasound"),
            ("PT", "PET"),
            ("MG", "Mammography"),
        ],
    )

    import_status = django_filters.ChoiceFilter(
        choices=ImagingSeries.ImportStatus.choices,
    )

    class Meta:
        model = ImagingSeries
        fields = [
            "modality",
            "import_status",
        ]

    def filter_search(self, queryset, name, value):
        value = (value or "").strip()

        if not value:
            return queryset

        return queryset.filter(
            Q(series_description__icontains=value)
            | Q(series_instance_uid__icontains=value)
            | Q(study__accession_number__icontains=value)
            | Q(study__patient__patient_number__icontains=value)
            | Q(study__patient__first_name__icontains=value)
            | Q(study__patient__last_name__icontains=value)
        )