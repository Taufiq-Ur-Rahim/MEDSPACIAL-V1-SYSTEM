
from django import forms
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserCreationForm

from src.services.users.models import User


class AdminUserCreationForm(UserCreationForm):
    """
    Custom creation form supporting email-based authentication.
    """

    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = (
            "email",
            "username",
        )

    def clean_email(self):
        email = self.cleaned_data["email"].strip()

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "This email address is already registered."
            )

        return email


@admin.register(User)
class CustomUserAdmin(UserAdmin):

    add_form = AdminUserCreationForm

    list_display = (
        "email",
        "username",
        "get_full_name_or_username",
        "platform_role",
        "is_active",
        "is_staff",
        "is_superuser",
        "date_joined",
    )

    list_filter = (
        "platform_role",
        "is_active",
        "is_staff",
        "is_superuser",
        "date_joined",
    )

    search_fields = (
        "email",
        "username",
        "first_name",
        "last_name",
        "phone_number",
    )

    ordering = ("-date_joined",)

    readonly_fields = (
        "date_joined",
        "last_login",
    )

    fieldsets = (
        (
            "Authentication",
            {
                "fields": (
                    "email",
                    "username",
                    "password",
                )
            },
        ),
        (
            "Personal Information",
            {
                "fields": (
                    "first_name",
                    "last_name",
                    "profile_image",
                    "phone_number",
                )
            },
        ),
        (
            "Platform Access",
            {
                "fields": (
                    "platform_role",
                    "is_active",
                    "is_staff",
                    "is_superuser",
                )
            },
        ),
        (
            "Django Permissions",
            {
                "fields": (
                    "groups",
                    "user_permissions",
                )
            },
        ),
        (
            "Important Dates",
            {
                "fields": (
                    "last_login",
                    "date_joined",
                )
            },
        ),
    )

    add_fieldsets = (
        (
            "Create Platform Account",
            {
                "classes": ("wide",),
                "fields": (
                    "email",
                    "username",
                    "password1",
                    "password2",
                    "platform_role",
                    "is_active",
                ),
            },
        ),
    )

    filter_horizontal = (
        "groups",
        "user_permissions",
    )

    def get_form(self, request, obj=None, **kwargs):
        """
        Keep the custom user form compatible with Django admin.
        """
        return super().get_form(
            request,
            obj,
            **kwargs,
        )
