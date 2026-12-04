
import django_filters
from django import forms
from django.db.models import Q

from .models import Study


class StudyFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(
        method="filter_search",
        label="Search",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Accession number, patient, description",
        }),
    )

    modality = django_filters.ChoiceFilter(
        choices=Study.Modality.choices,
        empty_label="All modalities",
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    status = django_filters.ChoiceFilter(
        choices=Study.Status.choices,
        empty_label="All statuses",
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    priority = django_filters.ChoiceFilter(
        choices=Study.Priority.choices,
        empty_label="All priorities",
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    class Meta:
        model = Study
        fields = ["modality", "status", "priority"]

    def filter_search(self, queryset, name, value):
        value = value.strip()
        if not value:
            return queryset

        return queryset.filter(
            Q(accession_number__icontains=value)
            | Q(study_description__icontains=value)
            | Q(body_region__icontains=value)
            | Q(patient__patient_number__icontains=value)
            | Q(patient__first_name__icontains=value)
            | Q(patient__middle_name__icontains=value)
            | Q(patient__last_name__icontains=value)
        ).distinct()
