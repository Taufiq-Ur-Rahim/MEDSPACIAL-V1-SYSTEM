
from django import forms
from django.contrib.auth import get_user_model

from src.services.organizations.models import (
    Organization,
    OrganizationMember,
)


User = get_user_model()


class OrganizationForm(forms.ModelForm):
    """
    Form for creating and updating organization profile information.

    Ownership and platform verification fields are deliberately excluded.
    Those fields must be controlled by the appropriate business workflow.
    """

    class Meta:
        model = Organization

        fields = (
            "thumbnail_image",
            "name",
            "tagline",
            "accreditation",
            "established_year",
            "description",
            "content",
            "phone",
            "email",
            "address",
            "country",
            "state",
            "city",
            "license_number",
            "license_expiry_date",
            "license_document",
            "other_documents",
        )

        widgets = {
            "thumbnail_image": forms.ClearableFileInput(
                attrs={"class": "form-control"}
            ),
            "name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter organization name",
                }
            ),
            "tagline": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Organization tagline",
                }
            ),
            "accreditation": forms.TextInput(
                attrs={"class": "form-control"}
            ),
            "established_year": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "e.g. 2020",
                    "min": 1,
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Brief organization description",
                }
            ),
            "content": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 6,
                }
            ),
            "phone": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Organization phone number",
                }
            ),
            "email": forms.EmailInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Organization email",
                }
            ),
            "address": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Organization address",
                }
            ),
            "country": forms.Select(
                attrs={"class": "form-select"}
            ),
            "state": forms.Select(
                attrs={"class": "form-select"}
            ),
            "city": forms.Select(
                attrs={"class": "form-select"}
            ),
            "license_number": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "License number",
                }
            ),
            "license_expiry_date": forms.DateInput(
                attrs={
                    "class": "form-control",
                    "type": "date",
                }
            ),
            "license_document": forms.ClearableFileInput(
                attrs={"class": "form-control"}
            ),
            "other_documents": forms.ClearableFileInput(
                attrs={"class": "form-control"}
            ),
        }

    def clean_name(self):
        name = self.cleaned_data["name"].strip()

        if not name:
            raise forms.ValidationError(
                "Organization name is required."
            )

        return name

    def clean_email(self):
        email = self.cleaned_data.get("email")

        return email.strip().lower() if email else email


class OrganizationMemberForm(forms.ModelForm):
    """
    Form for adding and updating organization memberships.

    The organization is supplied by the view, not selected by the user.
    Primary Admin assignment is reserved for the ownership workflow.
    """

    class Meta:
        model = OrganizationMember

        fields = (
            "user",
            "role",
            "permissions",
            "is_active",
        )

        widgets = {
            "user": forms.Select(
                attrs={"class": "form-select"}
            ),
            "role": forms.Select(
                attrs={"class": "form-select"}
            ),
            "permissions": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 4,
                    "placeholder": (
                        'Enter permissions as JSON, e.g. '
                        '{"can_manage_members": true}'
                    ),
                }
            ),
            "is_active": forms.CheckboxInput(
                attrs={"class": "form-check-input"}
            ),
        }

    def __init__(self, *args, **kwargs):
        self.organization = kwargs.pop("organization", None)

        super().__init__(*args, **kwargs)

        # Only active platform users can be added to an organization.
        self.fields["user"].queryset = User.objects.filter(
            is_active=True
        ).order_by("email")

        # Primary Admin cannot be assigned through ordinary membership
        # management. It is controlled by the organization ownership flow.
        self.fields["role"].choices = [
            choice
            for choice in OrganizationMember.Role.choices
            if choice[0] != OrganizationMember.Role.PRIMARY_ADMIN
        ]

        # Prevent duplicate membership within the same organization.
        if self.organization is not None:
            existing_members = OrganizationMember.objects.filter(
                organization=self.organization
            )

            if self.instance and self.instance.pk:
                existing_members = existing_members.exclude(
                    pk=self.instance.pk
                )

            existing_user_ids = existing_members.values_list(
                "user_id",
                flat=True,
            )

            self.fields["user"].queryset = (
                self.fields["user"].queryset.exclude(
                    pk__in=existing_user_ids
                )
                | User.objects.filter(
                    pk=self.instance.user_id
                )
                if self.instance and self.instance.pk
                else self.fields["user"].queryset.exclude(
                    pk__in=existing_user_ids
                )
            )

    def clean_permissions(self):
        permissions = self.cleaned_data.get("permissions")

        if permissions is None:
            return {}

        if not isinstance(permissions, dict):
            raise forms.ValidationError(
                "Permissions must be a valid JSON object."
            )

        return permissions
