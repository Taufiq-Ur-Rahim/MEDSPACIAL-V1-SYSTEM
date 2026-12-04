from django import forms

from src.services.studies.models import Study


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleFileField(forms.FileField):
    widget = MultipleFileInput

    def clean(self, data, initial=None):
        if not data:
            return []

        if not isinstance(data, (list, tuple)):
            data = [data]

        return [
            super(MultipleFileField, self).clean(item, initial)
            for item in data
        ]


class ImagingUploadForm(forms.Form):
    study = forms.ModelChoiceField(
        queryset=Study.objects.none(),
        label="Clinical Study",
        widget=forms.Select(attrs={
            "class": "form-select",
        }),
    )

    files = MultipleFileField(
        label="DICOM files",
        widget=MultipleFileInput(attrs={
            "class": "form-control",
            "accept": ".dcm,application/dicom",
        }),
        help_text=(
            "Select the DICOM files belonging to one series. "
            "Upload different series separately."
        ),
    )

    def __init__(
        self,
        *args,
        accessible_organizations=None,
        **kwargs,
    ):
        super().__init__(*args, **kwargs)

        if accessible_organizations is None:
            return

        self.fields["study"].queryset = (
            Study.objects.filter(
                organization__in=accessible_organizations,
                organization__is_active=True,
            )
            .exclude(status=Study.Status.CANCELLED)
            .select_related("organization", "patient")
            .order_by("-study_date")
        )

    def clean_files(self):
        files = self.cleaned_data["files"]

        if not files:
            raise forms.ValidationError(
                "Select at least one DICOM file."
            )

        if len(files) > 2000:
            raise forms.ValidationError(
                "You can upload up to 2,000 DICOM files per series."
            )

        total_size = sum(file.size for file in files)

        # Application-level safeguard. Adjust after testing with real studies.
        if total_size > 2 * 1024 * 1024 * 1024:
            raise forms.ValidationError(
                "The selected files exceed the 2 GB upload limit."
            )

        return files