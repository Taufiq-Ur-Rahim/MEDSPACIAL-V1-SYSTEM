
import django_filters

from django.forms import TextInput, Select

from src.services.users.models import User


class UserFilter(django_filters.FilterSet):

    first_name = django_filters.CharFilter(
        lookup_expr="icontains",
        widget=TextInput(attrs={
            "class": "form-control",
            "placeholder": "Search by first name",
        }),
    )

    last_name = django_filters.CharFilter(
        lookup_expr="icontains",
        widget=TextInput(attrs={
            "class": "form-control",
            "placeholder": "Search by last name",
        }),
    )

    email = django_filters.CharFilter(
        lookup_expr="icontains",
        widget=TextInput(attrs={
            "class": "form-control",
            "placeholder": "Search by email",
        }),
    )

    username = django_filters.CharFilter(
        lookup_expr="icontains",
        widget=TextInput(attrs={
            "class": "form-control",
            "placeholder": "Search by username",
        }),
    )

    platform_role = django_filters.ChoiceFilter(
        choices=User.PlatformRole.choices,
        empty_label="All platform roles",
        widget=Select(attrs={
            "class": "form-select",
        }),
    )

    is_active = django_filters.ChoiceFilter(
        choices=[
            ("true", "Active"),
            ("false", "Inactive"),
        ],
        method="filter_active",
        empty_label="All account statuses",
        widget=Select(attrs={
            "class": "form-select",
        }),
    )

    def filter_active(self, queryset, name, value):
        if value == "true":
            return queryset.filter(is_active=True)

        if value == "false":
            return queryset.filter(is_active=False)

        return queryset

    class Meta:
        model = User
        fields = [
            "first_name",
            "last_name",
            "email",
            "username",
            "platform_role",
            "is_active",
        ]
