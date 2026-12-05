
from django import forms
from django.db import transaction

from allauth.account.forms import SignupForm

from src.services.organizations.models import (
    Organization,
    OrganizationMember,
)


class OrganizationSignupForm(SignupForm):
    """
    Public MedSpatial registration.

    Creates:
    1. Global user account.
    2. Organization.
    3. Primary Admin membership.

    All database operations run inside one transaction.
    """

    first_name = forms.CharField(
        max_length=150,
        required=True,
        label="First Name",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Enter your first name",
                "autocomplete": "given-name",
            }
        ),
    )

    last_name = forms.CharField(
        max_length=150,
        required=True,
        label="Last Name",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Enter your last name",
                "autocomplete": "family-name",
            }
        ),
    )

    organization_name = forms.CharField(
        max_length=255,
        required=True,
        label="Organization Name",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Enter hospital or organizations name",
            }
        ),
    )

    organization_email = forms.EmailField(
        required=False,
        label="Organization Contact Email",
        widget=forms.EmailInput(
            attrs={
                "class": "form-control",
                "placeholder": "Organization email (optional)",
            }
        ),
    )

    organization_phone = forms.CharField(
        max_length=30,
        required=False,
        label="Organization Phone",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Organization contact number",
            }
        ),
    )

    organization_address = forms.CharField(
        max_length=255,
        required=False,
        label="Organization Address",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Organization address",
            }
        ),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.order_fields([
            "first_name",
            "last_name",
            "email",
            "password1",
            "password2",
            "organization_name",
            "organization_email",
            "organization_phone",
            "organization_address",
        ])

    def clean_organization_name(self):
        name = self.cleaned_data["organization_name"].strip()

        if not name:
            raise forms.ValidationError(
                "Organization name is required."
            )

        return name

    def clean_organization_email(self):
        email = self.cleaned_data.get("organization_email")

        return email.strip().lower() if email else ""

    @transaction.atomic
    def save(self, request):
        # Allauth creates the user using its configured adapter.
        user = super().save(request)

        # Save the additional profile information.
        user.first_name = self.cleaned_data["first_name"].strip()
        user.last_name = self.cleaned_data["last_name"].strip()

        user.save(update_fields=[
            "first_name",
            "last_name",
        ])

        # Create the organizations.
        organization = Organization.objects.create(
            name=self.cleaned_data["organization_name"],
            email=(
                self.cleaned_data.get("organization_email")
                or user.email
            ),
            phone=self.cleaned_data.get("organization_phone") or None,
            address=(
                self.cleaned_data.get("organization_address") or None
            ),
            owned_by=user,
        )

        # Register the creator as Primary Admin.
        OrganizationMember.objects.create(
            organization=organization,
            user=user,
            role=OrganizationMember.Role.PRIMARY_ADMIN,
            is_active=True,
        )

        return user
