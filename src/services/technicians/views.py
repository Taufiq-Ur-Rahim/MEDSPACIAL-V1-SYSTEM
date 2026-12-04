from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

from .filters import TechnicianFilter
from .forms import TechnicianForm
from .mixins import TechnicianOrganizationAccessMixin
from .models import Technician
from .services import save_technician


class TechnicianListView(TechnicianOrganizationAccessMixin, ListView):
    model = Technician
    template_name = "technicians/technician_list.html"
    context_object_name = "technicians"
    paginate_by = 20

    def get_queryset(self):
        queryset = super().get_queryset().order_by("first_name", "last_name")
        self.filter = TechnicianFilter(self.request.GET, queryset=queryset)
        return self.filter.qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["filter_form"] = self.filter.form
        return context


class TechnicianDetailView(TechnicianOrganizationAccessMixin, DetailView):
    model = Technician
    template_name = "technicians/technician_detail.html"
    context_object_name = "technician"


class TechnicianCreateView(TechnicianOrganizationAccessMixin, CreateView):
    model = Technician
    form_class = TechnicianForm
    template_name = "technicians/technician_form.html"

    def form_valid(self, form):
        self.require_manage(form.cleaned_data["organization"])
        self.object = save_technician(technician=form.save(commit=False), actor=self.request.user)
        messages.success(self.request, "Technician profile created successfully.")
        return redirect(self.get_success_url())


class TechnicianUpdateView(TechnicianOrganizationAccessMixin, UpdateView):
    model = Technician
    form_class = TechnicianForm
    template_name = "technicians/technician_form.html"
    context_object_name = "technician"

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        self.require_manage(obj.organization)
        return obj

    def form_valid(self, form):
        self.require_manage(form.cleaned_data["organization"])
        self.object = save_technician(technician=form.save(commit=False), actor=self.request.user)
        messages.success(self.request, "Technician profile updated successfully.")
        return redirect(self.get_success_url())


class TechnicianDeleteView(TechnicianOrganizationAccessMixin, DeleteView):
    model = Technician
    template_name = "technicians/technician_confirm_delete.html"
    context_object_name = "technician"
    success_url = reverse_lazy("technicians:technician_list")

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        self.require_manage(obj.organization)
        return obj

    def form_valid(self, form):
        # Preserve imaging attribution: this endpoint deactivates the profile.
        self.object.status = Technician.Status.INACTIVE
        self.object.save(update_fields=["status", "updated_at"])
        messages.success(self.request, "Technician profile deactivated.")
        return redirect(self.get_success_url())
