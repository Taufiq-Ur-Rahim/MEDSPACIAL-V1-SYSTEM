from django import forms
from django.contrib.auth import get_user_model

from src.services.organizations.models import Organization
from .models import Technician

User = get_user_model()


class TechnicianForm(forms.ModelForm):
    modalities = forms.MultipleChoiceField(
        choices=Technician.Modality.choices,
        required=False,
        widget=forms.SelectMultiple(attrs={"class": "form-select", "size": 6}),
        help_text="Select all imaging modalities the technician is qualified to handle.",
    )

    class Meta:
        model = Technician
        fields = (
            "organization", "user", "first_name", "last_name", "email",
            "phone_number", "employee_id", "qualification", "certification",
            "certification_number", "department", "designation",
            "years_of_experience", "modalities", "biography", "status",
        )
        widgets = {
            "organization": forms.Select(attrs={"class": "form-select"}),
            "user": forms.Select(attrs={"class": "form-select"}),
            "first_name": forms.TextInput(attrs={"class": "form-control"}),
            "last_name": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "phone_number": forms.TextInput(attrs={"class": "form-control"}),
            "employee_id": forms.TextInput(attrs={"class": "form-control"}),
            "qualification": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "certification": forms.TextInput(attrs={"class": "form-control"}),
            "certification_number": forms.TextInput(attrs={"class": "form-control"}),
            "department": forms.TextInput(attrs={"class": "form-control"}),
            "designation": forms.TextInput(attrs={"class": "form-control"}),
            "years_of_experience": forms.NumberInput(attrs={"class": "form-control", "min": 0, "max": 80}),
            "biography": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
            "status": forms.Select(attrs={"class": "form-select"}),
        }

    def __init__(self, *args, actor=None, **kwargs):
        super().__init__(*args, **kwargs)
        if actor is not None:
            from django.db.models import Q
            organizations = Organization.objects.all()
            if not (actor.is_superuser or getattr(actor, "is_platform_admin", False)):
                organizations = organizations.filter(
                    Q(owned_by=actor) | Q(members__user=actor, members__is_active=True)
                ).distinct()
            self.fields["organization"].queryset = organizations.order_by("name")
        self.fields["user"].queryset = User.objects.filter(is_active=True).order_by("email")
        self.fields["user"].required = False
        self.fields["user"].empty_label = "No platform login linked"

    def clean_employee_id(self):
        return (self.cleaned_data.get("employee_id") or "").strip().upper()

    def clean_first_name(self):
        value = self.cleaned_data["first_name"].strip()
        if not value:
            raise forms.ValidationError("First name is required.")
        return value
