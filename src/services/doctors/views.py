from django.contrib import messages
from django.http import HttpResponseNotAllowed
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

from .filters import DoctorFilter
from .forms import DoctorForm
from .mixins import DoctorOrganizationAccessMixin
from .models import Doctor
from .services import save_doctor


class DoctorListView(DoctorOrganizationAccessMixin, ListView):
    model = Doctor
    template_name = "doctors/doctor_list.html"
    context_object_name = "doctors"
    paginate_by = 20

    def get_queryset(self):
        queryset = super().get_queryset().order_by("first_name", "last_name")
        self.filter = DoctorFilter(self.request.GET, queryset=queryset)
        return self.filter.qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["filter_form"] = self.filter.form
        return context


class DoctorDetailView(DoctorOrganizationAccessMixin, DetailView):
    model = Doctor
    template_name = "doctors/doctor_detail.html"
    context_object_name = "doctor"


class DoctorCreateView(DoctorOrganizationAccessMixin, CreateView):
    model = Doctor
    form_class = DoctorForm
    template_name = "doctors/doctor_form.html"

    def form_valid(self, form):
        self.require_manage(form.cleaned_data["organization"])
        self.object = save_doctor(doctor=form.save(commit=False), actor=self.request.user)
        messages.success(self.request, "Doctor profile created successfully.")
        return redirect(self.get_success_url())


class DoctorUpdateView(DoctorOrganizationAccessMixin, UpdateView):
    model = Doctor
    form_class = DoctorForm
    template_name = "doctors/doctor_form.html"
    context_object_name = "doctor"

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        self.require_manage(obj.organization)
        return obj

    def form_valid(self, form):
        self.require_manage(form.cleaned_data["organization"])
        self.object = save_doctor(doctor=form.save(commit=False), actor=self.request.user)
        messages.success(self.request, "Doctor profile updated successfully.")
        return redirect(self.get_success_url())


class DoctorDeleteView(DoctorOrganizationAccessMixin, DeleteView):
    model = Doctor
    template_name = "doctors/doctor_confirm_delete.html"
    context_object_name = "doctor"
    success_url = reverse_lazy("doctors:doctor_list")

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        self.require_manage(obj.organization)
        return obj

    def form_valid(self, form):
        # Preserve clinical attribution: this endpoint deactivates the profile.
        self.object.status = Doctor.Status.INACTIVE
        self.object.save(update_fields=["status", "updated_at"])
        messages.success(self.request, "Doctor profile deactivated.")
        return redirect(self.get_success_url())
