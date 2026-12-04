
from django import forms
from django.db.models import Q

from src.services.patients.models import Patient
from src.services.doctors.models import Doctor
from src.services.technicians.models import Technician

from .models import Study


class StudyForm(forms.ModelForm):

    class Meta:
        model = Study
        fields = [
            "organization",
            "patient",
            "accession_number",
            "modality",
            "study_description",
            "body_region",
            "clinical_indication",
            "clinical_notes",
            "referring_doctor",
            "assigned_technician",
            "study_date",
            "priority",
            "status",
            "contrast_used",
            "contrast_details",
        ]
        widgets = {
            "organization": forms.Select(attrs={"class": "form-select"}),
            "patient": forms.Select(attrs={"class": "form-select"}),
            "accession_number": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "e.g. MS-2026-00001",
            }),
            "modality": forms.Select(attrs={"class": "form-select"}),
            "study_description": forms.TextInput(attrs={"class": "form-control"}),
            "body_region": forms.TextInput(attrs={"class": "form-control"}),
            "clinical_indication": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "clinical_notes": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "referring_doctor": forms.Select(attrs={"class": "form-select"}),
            "assigned_technician": forms.Select(attrs={"class": "form-select"}),
            "study_date": forms.DateTimeInput(
                attrs={"class": "form-control", "type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            ),
            "priority": forms.Select(attrs={"class": "form-select"}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "contrast_used": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "contrast_details": forms.TextInput(attrs={"class": "form-control"}),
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
        accessible_organizations = accessible_organizations

        if accessible_organizations is None:
            self.fields["organization"].queryset = self.fields["organization"].queryset.none()
        else:
            self.fields["organization"].queryset = accessible_organizations

        organization_ids = (
            accessible_organizations.values_list("pk", flat=True)
            if accessible_organizations is not None
            else []
        )

        patient_qs = Patient.objects.filter(
            organization_id__in=organization_ids,
            status=Patient.Status.ACTIVE,
        ).select_related("organization")

        doctor_qs = Doctor.objects.filter(
            organization_id__in=organization_ids,
            status=Doctor.Status.ACTIVE,
        ).select_related("organization")

        technician_qs = Technician.objects.filter(
            organization_id__in=organization_ids,
            status=Technician.Status.ACTIVE,
        ).select_related("organization")

        # Retain existing related objects in edit forms, even if later
        # deactivated, so historical records remain editable where allowed.
        if self.instance and self.instance.pk:
            patient_qs = Patient.objects.filter(
                Q(pk=self.instance.patient_id) | Q(pk__in=patient_qs.values("pk"))
            )
            if self.instance.referring_doctor_id:
                doctor_qs = Doctor.objects.filter(
                    Q(pk=self.instance.referring_doctor_id)
                    | Q(pk__in=doctor_qs.values("pk"))
                )
            if self.instance.assigned_technician_id:
                technician_qs = Technician.objects.filter(
                    Q(pk=self.instance.assigned_technician_id)
                    | Q(pk__in=technician_qs.values("pk"))
                )

            self.fields["organization"].disabled = True
            self.fields["patient"].disabled = True

        self.fields["patient"].queryset = patient_qs
        self.fields["referring_doctor"].queryset = doctor_qs
        self.fields["assigned_technician"].queryset = technician_qs

        self.fields["referring_doctor"].required = False
        self.fields["assigned_technician"].required = False
        self.fields["body_region"].required = False
        self.fields["clinical_indication"].required = False
        self.fields["clinical_notes"].required = False
        self.fields["contrast_details"].required = False

        self.fields["study_date"].input_formats = ["%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M:%S"]

    def clean_accession_number(self):
        return (self.cleaned_data.get("accession_number") or "").strip().upper()

    def clean(self):
        cleaned = super().clean()

        organization = cleaned.get("organization")
        patient = cleaned.get("patient")
        doctor = cleaned.get("referring_doctor")
        technician = cleaned.get("assigned_technician")

        if organization and patient and patient.organization_id != organization.pk:
            self.add_error("patient", "The patient must belong to the selected organization.")

        if organization and doctor and doctor.organization_id != organization.pk:
            self.add_error("referring_doctor", "The doctor must belong to the selected organization.")

        if organization and technician and technician.organization_id != organization.pk:
            self.add_error("assigned_technician", "The technician must belong to the selected organization.")

        return cleaned


class StudyCancellationForm(forms.Form):
    cancellation_reason = forms.CharField(
        label="Reason for cancellation",
        widget=forms.Textarea(attrs={
            "class": "form-control",
            "rows": 4,
            "placeholder": "Explain why this study is being cancelled.",
        }),
    )
