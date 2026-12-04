
from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView,
)

from .filters import PatientFilter
from .forms import PatientForm
from .mixins import PatientAccessMixin
from .models import Patient
from .services import save_patient, deactivate_patient


class PatientListView(PatientAccessMixin, ListView):
    model = Patient
    template_name = "patients/patient_list.html"
    context_object_name = "patients"
    paginate_by = 20

    def get_queryset(self):
        queryset = self.get_accessible_patient_queryset().order_by(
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


class PatientDetailView(PatientAccessMixin, DetailView):
    model = Patient
    template_name = "patients/patient_detail.html"
    context_object_name = "patient"

    def get_queryset(self):
        return self.get_accessible_patient_queryset()


class PatientCreateView(PatientAccessMixin, CreateView):
    model = Patient
    form_class = PatientForm
    template_name = "patients/patient_form.html"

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
        return reverse_lazy("patients:patient_list")


class PatientUpdateView(PatientAccessMixin, UpdateView):
    model = Patient
    form_class = PatientForm
    template_name = "patients/patient_form.html"
    context_object_name = "patient"

    def get_queryset(self):
        return self.get_accessible_patient_queryset()

    def get_object(self, queryset=None):
        patient = super().get_object(queryset)

        self.require_patient_management(patient.organization)

        return patient

    def form_valid(self, form):
        patient = self.get_object()

        self.require_patient_management(patient.organization)

        self.object = save_patient(
            patient=form.save(commit=False),
            actor=self.request.user,
        )

        messages.success(
            self.request,
            "Patient information updated successfully.",
        )

        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse_lazy("patients:patient_list")


class PatientDeleteView(PatientAccessMixin, DeleteView):
    model = Patient
    template_name = "patients/patient_confirm_delete.html"
    context_object_name = "patient"
    success_url = reverse_lazy("patients:patient_list")

    def get_queryset(self):
        return self.get_accessible_patient_queryset()

    def get_object(self, queryset=None):
        patient = super().get_object(queryset)

        self.require_patient_management(patient.organization)

        return patient

    def form_valid(self, form):
        patient = self.get_object()

        deactivate_patient(patient=patient)

        messages.success(
            self.request,
            "Patient record deactivated successfully.",
        )

        return redirect(self.success_url)
