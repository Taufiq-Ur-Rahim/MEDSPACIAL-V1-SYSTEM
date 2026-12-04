
from django import forms

from src.services.organizations.models import Organization

from .models import Patient


class PatientForm(forms.ModelForm):
    """
    Form for creating and updating patient records.

    Organization choices are restricted to organizations
    accessible to the current user.
    """

    class Meta:
        model = Patient

        fields = [
            "organization",
            "patient_number",
            "first_name",
            "middle_name",
            "last_name",
            "date_of_birth",
            "gender",
            "blood_group",
            "email",
            "phone_number",
            "alternate_phone_number",
            "address",
            "city",
            "state",
            "postal_code",
            "country",
            "emergency_contact_name",
            "emergency_contact_relationship",
            "emergency_contact_phone",
            "known_allergies",
            "medical_notes",
            "status",
        ]

        widgets = {
            "organization": forms.Select(
                attrs={"class": "form-select"}
            ),
            "patient_number": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter patient registration number",
                }
            ),
            "first_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "First name",
                }
            ),
            "middle_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Middle name (optional)",
                }
            ),
            "last_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Last name",
                }
            ),
            "date_of_birth": forms.DateInput(
                attrs={
                    "class": "form-control",
                    "type": "date",
                }
            ),
            "gender": forms.Select(
                attrs={"class": "form-select"}
            ),
            "blood_group": forms.Select(
                attrs={"class": "form-select"}
            ),
            "email": forms.EmailInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Email address",
                }
            ),
            "phone_number": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Primary phone number",
                }
            ),
            "alternate_phone_number": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Alternate phone number",
                }
            ),
            "address": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 2,
                    "placeholder": "Street address",
                }
            ),
            "city": forms.TextInput(
                attrs={"class": "form-control"}
            ),
            "state": forms.TextInput(
                attrs={"class": "form-control"}
            ),
            "postal_code": forms.TextInput(
                attrs={"class": "form-control"}
            ),
            "country": forms.TextInput(
                attrs={"class": "form-control"}
            ),
            "emergency_contact_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Emergency contact name",
                }
            ),
            "emergency_contact_relationship": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Relationship to patient",
                }
            ),
            "emergency_contact_phone": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Emergency contact phone",
                }
            ),
            "known_allergies": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Record known allergies, if any",
                }
            ),
            "medical_notes": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 4,
                    "placeholder": "Relevant medical notes",
                }
            ),
            "status": forms.Select(
                attrs={"class": "form-select"}
            ),
        }

    def __init__(
        self,
        *args,
        actor=None,
        accessible_organizations=None,
        **kwargs,
    ):
        super().__init__(*args, **kwargs)

        self.actor = actor

        if accessible_organizations is None:
            accessible_organizations = Organization.objects.none()

        self.fields["organization"].queryset = (
            accessible_organizations
        )

        self.fields["organization"].empty_label = (
            "Select organization"
        )

        self.fields["patient_number"].help_text = (
            "This number must be unique within the selected organization."
        )

        optional_fields = [
            "date_of_birth",
            "middle_name",
            "last_name",
            "blood_group",
            "email",
            "phone_number",
            "alternate_phone_number",
            "address",
            "city",
            "state",
            "postal_code",
            "country",
            "emergency_contact_name",
            "emergency_contact_relationship",
            "emergency_contact_phone",
            "known_allergies",
            "medical_notes",
        ]

        for field_name in optional_fields:
            self.fields[field_name].required = False

        if self.instance and self.instance.pk:
            self.fields["organization"].disabled = True

    def clean_organization(self):
        organization = self.cleaned_data.get("organization")

        if organization is None:
            raise forms.ValidationError(
                "Please select an organization."
            )

        if not self.fields["organization"].queryset.filter(
            pk=organization.pk
        ).exists():
            raise forms.ValidationError(
                "You do not have access to this organization."
            )

        return organization

    def clean_patient_number(self):
        patient_number = self.cleaned_data.get("patient_number")

        if patient_number:
            patient_number = patient_number.strip().upper()

        return patient_number

    def clean_email(self):
        email = self.cleaned_data.get("email")
        return email.strip().lower() if email else email

    def clean(self):
        cleaned_data = super().clean()

        organization = cleaned_data.get("organization")
        patient_number = cleaned_data.get("patient_number")

        if organization and patient_number:
            duplicate = Patient.objects.filter(
                organization=organization,
                patient_number__iexact=patient_number,
            )

            if self.instance and self.instance.pk:
                duplicate = duplicate.exclude(
                    pk=self.instance.pk
                )

            if duplicate.exists():
                self.add_error(
                    "patient_number",
                    "This patient number already exists "
                    "in the selected organization.",
                )

        return cleaned_data
