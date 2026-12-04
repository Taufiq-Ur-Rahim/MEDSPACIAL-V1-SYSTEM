from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy

from .filters import PatientFilter
from .forms import PatientForm
from .mixins import (
    PatientOrganizationAccessMixin,
    GenericListViewMixin,
    GenericDetailViewMixin,
    GenericCreateViewMixin,
    GenericUpdateViewMixin,
    GenericDeleteViewMixin,
)
from .models import Patient
from .services import save_patient, deactivate_patient


PATIENT_LIST_URL = reverse_lazy("patients:patient_list")


# ---------------------------------------------------------------------
# Patient list
# ---------------------------------------------------------------------

class PatientListView(
    PatientOrganizationAccessMixin,
    GenericListViewMixin,
):
    model = Patient
    form_class = PatientForm
    filter_class = PatientFilter
    template_name = "patients/patient_list.html"
    context_object_name = "patients"
    paginated_items = 20

    def get_queryset(self):
        queryset = super().get_queryset().order_by(
            "first_name",
            "last_name",
        )

        self.filter = PatientFilter(
            self.request.GET,
            queryset=queryset,
        )

        return self.filter.qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["filter_form"] = self.filter.form
        return context


# ---------------------------------------------------------------------
# Patient detail
# ---------------------------------------------------------------------

class PatientDetailView(
    PatientOrganizationAccessMixin,
    GenericDetailViewMixin,
):
    model = Patient
    form_class = PatientForm
    template_name = "patients/patient_detail.html"
    context_object_name = "patient"

    def get_queryset(self):
        return super().get_queryset()

    def get_object(self, queryset=None):
        queryset = queryset if queryset is not None else self.get_queryset()

        return get_object_or_404(
            queryset,
            pk=self.kwargs["pk"],
        )


# ---------------------------------------------------------------------
# Patient creation
# ---------------------------------------------------------------------

class PatientCreateView(
    PatientOrganizationAccessMixin,
    GenericCreateViewMixin,
):
    model = Patient
    form_class = PatientForm
    template_name = "patients/patient_form.html"
    success_url = PATIENT_LIST_URL

    def form_valid(self, form):
        organization = form.cleaned_data["organization"]

        self.require_patient_management(organization)

        self.object = save_patient(
            patient=form.save(commit=False),
            actor=self.request.user,
        )

        messages.success(
            self.request,
            "Patient registered successfully.",
        )

        return redirect(self.get_success_url())

    def get_success_url(self):
        return self.success_url


# ---------------------------------------------------------------------
# Patient update
# ---------------------------------------------------------------------

class PatientUpdateView(
    PatientOrganizationAccessMixin,
    GenericUpdateViewMixin,
):
    model = Patient
    form_class = PatientForm
    template_name = "patients/patient_form.html"
    context_object_name = "patient"
    success_url = PATIENT_LIST_URL

    def get_object(self, queryset=None):
        queryset = queryset if queryset is not None else self.get_queryset()

        patient = get_object_or_404(
            queryset,
            pk=self.kwargs["pk"],
        )

        self.require_patient_management(patient.organization)

        return patient

    def form_valid(self, form):
        patient = form.save(commit=False)

        # The organization field is disabled on updates, and this
        # additional check prevents an organization change through
        # a crafted request.
        self.require_patient_management(patient.organization)

        self.object = save_patient(
            patient=patient,
            actor=self.request.user,
        )

        messages.success(
            self.request,
            "Patient information updated successfully.",
        )

        return redirect(self.get_success_url())

    def get_success_url(self):
        return self.success_url


# ---------------------------------------------------------------------
# Patient deactivation
# ---------------------------------------------------------------------

class PatientDeleteView(
    PatientOrganizationAccessMixin,
    GenericDeleteViewMixin,
):
    model = Patient
    template_name = "patients/patient_confirm_delete.html"
    context_object_name = "patient"
    success_url = PATIENT_LIST_URL

    def get_object(self):
        patient = get_object_or_404(
            self.get_queryset(),
            pk=self.kwargs["pk"],
        )

        self.require_patient_management(patient.organization)

        return patient

    def get(self, request, *args, **kwargs):
        """
        Show the existing confirmation page.

        The actual state change only happens through POST.
        """
        self.object = self.get_object()

        return render(
            request,
            self.template_name,
            {
                "object": self.object,
                "patient": self.object,
            },
        )

    def post(self, request, *args, **kwargs):
        """
        Deactivate rather than physically delete a patient.

        This preserves references from studies, imaging records,
        segmentation results, and future clinical modules.
        """
        patient = self.get_object()

        if patient.status == Patient.Status.INACTIVE:
            messages.info(
                request,
                "This patient record is already inactive.",
            )
        else:
            deactivate_patient(patient=patient)

            messages.success(
                request,
                "Patient record deactivated successfully.",
            )

        return redirect(self.success_url)