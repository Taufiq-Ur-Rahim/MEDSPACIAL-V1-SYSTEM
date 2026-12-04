
import django_filters
from django import forms

from src.services.organizations.models import (
    Organization,
    OrganizationMember,
)


class OrganizationFilter(django_filters.FilterSet):

    name = django_filters.CharFilter(
        field_name="name",
        lookup_expr="icontains",
        label="Organization Name",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Search organization name",
            }
        ),
    )

    email = django_filters.CharFilter(
        field_name="email",
        lookup_expr="icontains",
        label="Email",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Search email",
            }
        ),
    )

    phone = django_filters.CharFilter(
        field_name="phone",
        lookup_expr="icontains",
        label="Phone",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Search phone",
            }
        ),
    )

    city = django_filters.CharFilter(
        field_name="city__name",
        lookup_expr="icontains",
        label="City",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Search city",
            }
        ),
    )

    state = django_filters.CharFilter(
        field_name="state__name",
        lookup_expr="icontains",
        label="State / Region",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Search state",
            }
        ),
    )

    country = django_filters.CharFilter(
        field_name="country__name",
        lookup_expr="icontains",
        label="Country",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Search country",
            }
        ),
    )

    verification_status = django_filters.ChoiceFilter(
        choices=Organization.VerificationStatus.choices,
        label="Verification Status",
        empty_label="All verification statuses",
        widget=forms.Select(
            attrs={"class": "form-select"}
        ),
    )

    is_active = django_filters.BooleanFilter(
        label="Active Status",
        widget=forms.Select(
            attrs={"class": "form-select"},
            choices=[
                ("", "All"),
                ("true", "Active"),
                ("false", "Inactive"),
            ],
        ),
    )

    class Meta:
        model = Organization
        fields = [
            "name",
            "email",
            "phone",
            "city",
            "state",
            "country",
            "verification_status",
            "is_active",
        ]


class OrganizationMemberFilter(django_filters.FilterSet):

    user = django_filters.CharFilter(
        field_name="user__email",
        lookup_expr="icontains",
        label="Member Email",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Search member email",
            }
        ),
    )

    role = django_filters.ChoiceFilter(
        choices=OrganizationMember.Role.choices,
        label="Organization Role",
        empty_label="All roles",
        widget=forms.Select(
            attrs={"class": "form-select"}
        ),
    )

    is_active = django_filters.BooleanFilter(
        label="Membership Status",
        widget=forms.Select(
            attrs={"class": "form-select"},
            choices=[
                ("", "All"),
                ("true", "Active"),
                ("false", "Inactive"),
            ],
        ),
    )

    class Meta:
        model = OrganizationMember
        fields = [
            "user",
            "role",
            "is_active",
        ]
