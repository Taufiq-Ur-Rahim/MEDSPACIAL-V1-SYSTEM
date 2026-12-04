import django_filters
from django import forms

from .models import Doctor


class DoctorFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method="filter_search", label="Search")
    specialization = django_filters.CharFilter(
        field_name="specialization", lookup_expr="icontains",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Specialization"}),
    )
    department = django_filters.CharFilter(
        field_name="department", lookup_expr="icontains",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Department"}),
    )
    status = django_filters.ChoiceFilter(
        choices=Doctor.Status.choices, empty_label="All statuses",
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    class Meta:
        model = Doctor
        fields = ["specialization", "department", "status"]

    def filter_search(self, queryset, name, value):
        from django.db.models import Q
        return queryset.filter(
            Q(first_name__icontains=value)
            | Q(last_name__icontains=value)
            | Q(registration_number__icontains=value)
            | Q(email__icontains=value)
            | Q(phone_number__icontains=value)
        )
