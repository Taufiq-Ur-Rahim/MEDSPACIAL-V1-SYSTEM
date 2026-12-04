from django import forms
from django.contrib.auth import get_user_model

from src.services.organizations.models import Organization
from .models import Doctor

User = get_user_model()


class DoctorForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = (
            "organization", "user", "first_name", "last_name", "email",
            "phone_number", "registration_number",
            "registration_issuing_authority", "registration_expiry_date",
            "specialization", "qualification", "department", "designation",
            "years_of_experience", "biography", "status",
        )
        widgets = {
            "organization": forms.Select(attrs={"class": "form-select"}),
            "user": forms.Select(attrs={"class": "form-select"}),
            "first_name": forms.TextInput(attrs={"class": "form-control"}),
            "last_name": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "phone_number": forms.TextInput(attrs={"class": "form-control"}),
            "registration_number": forms.TextInput(attrs={"class": "form-control"}),
            "registration_issuing_authority": forms.TextInput(attrs={"class": "form-control"}),
            "registration_expiry_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "specialization": forms.TextInput(attrs={"class": "form-control"}),
            "qualification": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "department": forms.TextInput(attrs={"class": "form-control"}),
            "designation": forms.TextInput(attrs={"class": "form-control"}),
            "years_of_experience": forms.NumberInput(attrs={"class": "form-control", "min": 0, "max": 80}),
            "biography": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
            "status": forms.Select(attrs={"class": "form-select"}),
        }

    def __init__(self, *args, actor=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.actor = actor
        if actor is not None:
            self.fields["organization"].queryset = Organization.objects.filter(
                pk__in=self._accessible_org_ids(actor)
            ).order_by("name")
        self.fields["user"].queryset = User.objects.filter(is_active=True).order_by("email")
        self.fields["user"].required = False
        self.fields["user"].empty_label = "No platform login linked"

    @staticmethod
    def _accessible_org_ids(user):
        from django.db.models import Q
        if user.is_superuser or getattr(user, "is_platform_admin", False):
            return Organization.objects.values_list("pk", flat=True)
        return Organization.objects.filter(
            Q(owned_by=user) | Q(members__user=user, members__is_active=True)
        ).values_list("pk", flat=True).distinct()

    def clean_first_name(self):
        value = self.cleaned_data["first_name"].strip()
        if not value:
            raise forms.ValidationError("First name is required.")
        return value

    def clean_registration_number(self):
        return (self.cleaned_data.get("registration_number") or "").strip().upper()
