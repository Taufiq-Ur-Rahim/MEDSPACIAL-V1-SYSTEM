import django_filters
from django import forms
from django.db.models import Q

from .models import Patient


class PatientFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(
        method="filter_search",
        label="Search",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Search name, patient number, email or phone",
            }
        ),
    )

    gender = django_filters.ChoiceFilter(
        choices=Patient.Gender.choices,
        empty_label="All genders",
        widget=forms.Select(
            attrs={"class": "form-select"}
        ),
    )

    blood_group = django_filters.ChoiceFilter(
        choices=Patient.BloodGroup.choices,
        empty_label="All blood groups",
        widget=forms.Select(
            attrs={"class": "form-select"}
        ),
    )

    status = django_filters.ChoiceFilter(
        choices=Patient.Status.choices,
        empty_label="All statuses",
        widget=forms.Select(
            attrs={"class": "form-select"}
        ),
    )

    city = django_filters.CharFilter(
        field_name="city",
        lookup_expr="icontains",
        label="City",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Filter by city",
            }
        ),
    )

    date_of_birth = django_filters.DateFromToRangeFilter(
        label="Date of birth",
        widget=django_filters.widgets.RangeWidget(
            attrs={
                "class": "form-control",
                "type": "date",
            }
        ),
    )

    class Meta:
        model = Patient
        fields = [
            "gender",
            "blood_group",
            "status",
            "city",
            "date_of_birth",
        ]

    def filter_search(self, queryset, name, value):
        value = value.strip()

        if not value:
            return queryset

        return queryset.filter(
            Q(patient_number__icontains=value)
            | Q(first_name__icontains=value)
            | Q(middle_name__icontains=value)
            | Q(last_name__icontains=value)
            | Q(email__icontains=value)
            | Q(phone_number__icontains=value)
            | Q(alternate_phone_number__icontains=value)
        ).distinct()
