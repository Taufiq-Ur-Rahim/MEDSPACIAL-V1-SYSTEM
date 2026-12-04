from django.contrib import messages
from django.core.exceptions import ValidationError
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.generic import DetailView, ListView, FormView

from .filters import ImagingSeriesFilter
from .forms import ImagingUploadForm
from .mixins import (
    ImagingOrganizationAccessMixin,
    GenericListViewMixin,
    GenericDetailViewMixin,
    GenericCreateViewMixin,
    GenericUpdateViewMixin,
    GenericDeleteViewMixin,
)
from .models import ImagingInstance, ImagingSeries
from .services import import_dicom_series


class ImagingSeriesListView(
    ImagingOrganizationAccessMixin,
    GenericListViewMixin,
):
    model = ImagingSeries
    template_name = "imaging/series_list.html"
    context_object_name = "series_list"
    paginate_by = 20

    def get_queryset(self):
        queryset = (
            self.get_accessible_series()
            .order_by("-uploaded_at")
        )

        self.filter = ImagingSeriesFilter(
            self.request.GET,
            queryset=queryset,
        )

        return self.filter.qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["filter_form"] = self.filter.form
        context["total_series"] = self.get_accessible_series().count()
        return context


class ImagingSeriesDetailView(
    ImagingOrganizationAccessMixin,
    GenericDetailViewMixin,
):
    model = ImagingSeries
    template_name = "imaging/series_detail.html"
    context_object_name = "series"

    def get_queryset(self):
        return self.get_accessible_series().prefetch_related("instances")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["instances"] = (
            self.object.instances
            .order_by("instance_number", "created_at")
        )

        return context


class ImagingUploadView(
    GenericCreateViewMixin,
    ImagingOrganizationAccessMixin,
):
    template_name = "imaging/series_upload.html"
    form_class = ImagingUploadForm

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["accessible_organizations"] = (
            self.accessible_organizations()
        )
        return kwargs

    def form_valid(self, form):
        study = form.cleaned_data["study"]

        self.require_imaging_management(study.organization)

        try:
            series = import_dicom_series(
                study=study,
                uploaded_files=form.cleaned_data["files"],
                actor=self.request.user,
            )

        except ValidationError as exc:
            if hasattr(exc, "message_dict"):
                for field, errors in exc.message_dict.items():
                    for error in errors:
                        form.add_error(None, f"{field}: {error}")
            else:
                for error in exc.messages:
                    form.add_error(None, error)

            return self.form_invalid(form)

        messages.success(
            self.request,
            (
                f"DICOM series imported successfully. "
                f"{series.instance_count} instances received."
            ),
        )

        return redirect(
            reverse(
                "imaging:series_detail",
                kwargs={"pk": series.pk},
            )
        )


class ImagingInstanceDownloadView(
    ImagingOrganizationAccessMixin,
    GenericDetailViewMixin,
):
    """
    Authorized download endpoint.

    Never expose FileField.url for original DICOM files.
    """

    model = ImagingInstance

    def get(self, request, *args, **kwargs):
        series = self.get_series_object(kwargs["series_pk"])

        instance = get_object_or_404(
            ImagingInstance.objects.filter(
                organization=series.organization,
                series=series,
            ),
            pk=kwargs["instance_pk"],
        )

        if not instance.file:
            raise Http404("DICOM file not found.")

        try:
            file_handle = instance.file.open("rb")
        except (FileNotFoundError, OSError):
            raise Http404("The original DICOM file is unavailable.")

        response = FileResponse(
            file_handle,
            content_type="application/dicom",
            as_attachment=True,
            filename=f"instance-{instance.pk}.dcm",
        )

        response["X-Content-Type-Options"] = "nosniff"
        response["Cache-Control"] = "private, no-store"
        response["Pragma"] = "no-cache"

        return response