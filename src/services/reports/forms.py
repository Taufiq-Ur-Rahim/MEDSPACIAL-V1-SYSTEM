from django import forms
from django.db.models import Q

from src.services.studies.models import Study

from .models import Report, ReportAddendum


class ReportForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = [
            "study",
            "clinical_history",
            "technique",
            "comparison",
            "findings",
            "impression",
            "recommendations",
            "report_notes",
        ]
        widgets = {
            "study": forms.Select(attrs={"class": "form-select"}),
            "clinical_history": forms.Textarea(
                attrs={"class": "form-control", "rows": 3}
            ),
            "technique": forms.Textarea(
                attrs={"class": "form-control", "rows": 3}
            ),
            "comparison": forms.Textarea(
                attrs={"class": "form-control", "rows": 2}
            ),
            "findings": forms.Textarea(
                attrs={"class": "form-control", "rows": 7}
            ),
            "impression": forms.Textarea(
                attrs={"class": "form-control", "rows": 4}
            ),
            "recommendations": forms.Textarea(
                attrs={"class": "form-control", "rows": 3}
            ),
            "report_notes": forms.Textarea(
                attrs={"class": "form-control", "rows": 3}
            ),
        }

    def __init__(
        self,
        *args,
        accessible_studies=None,
        **kwargs,
    ):
        super().__init__(*args, **kwargs)

        if accessible_studies is None:
            self.fields["study"].queryset = Study.objects.none()
        else:
            self.fields["study"].queryset = accessible_studies

        if self.instance and self.instance.pk:
            self.fields["study"].disabled = True
            self.fields["study"].queryset = Study.objects.filter(
                pk=self.instance.study_id
            )

        self.fields["study"].empty_label = "Select a completed or active Study"
        self.fields["clinical_history"].required = False
        self.fields["technique"].required = False
        self.fields["comparison"].required = False
        self.fields["recommendations"].required = False
        self.fields["report_notes"].required = False

    def clean(self):
        cleaned = super().clean()
        study = cleaned.get("study")

        if study and study.status == Study.Status.CANCELLED:
            self.add_error("study", "Cancelled Studies cannot have reports.")

        return cleaned


class ReportAddendumForm(forms.ModelForm):
    class Meta:
        model = ReportAddendum
        fields = ["content"]
        widgets = {
            "content": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 4,
                    "placeholder": "Enter the correction or supplementary note...",
                }
            ),
        }