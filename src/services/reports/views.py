from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from .filters import ReportFilter
from .forms import ReportAddendumForm, ReportForm
from .mixins import (
    GenericListViewMixin,
    GenericDetailViewMixin,
    GenericCreateViewMixin,
    GenericUpdateViewMixin,
    GenericDeleteViewMixin,
    ReportOrganizationAccessMixin,
)
from .models import Report
from .services import (
    add_report_addendum,
    finalize_report,
    save_report_draft,
)


REPORT_LIST_URL = reverse_lazy("reports:report_list")


class ReportListView(ReportOrganizationAccessMixin, GenericListViewMixin):
    model = Report
    template_name = "reports/report_list.html"
    context_object_name = "reports"
    paginate_by = 20

    def get_queryset(self):
        queryset = self.get_accessible_reports().order_by("-created_at")
        self.filter = ReportFilter(self.request.GET, queryset=queryset)
        return self.filter.qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["filter_form"] = self.filter.form
        context["total_reports"] = self.get_accessible_reports().count()
        context["draft_count"] = self.get_accessible_reports().filter(
            status=Report.Status.DRAFT
        ).count()
        context["final_count"] = self.get_accessible_reports().filter(
            status=Report.Status.FINAL
        ).count()
        context["can_create_report"] = self.manageable_organizations().exists()
        return context


class ReportDetailView(ReportOrganizationAccessMixin, GenericDetailViewMixin):
    model = Report
    template_name = "reports/report_detail.html"
    context_object_name = "report"

    def get_queryset(self):
        return self.get_accessible_reports()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["can_manage_report"] = self.can_manage_reports(
            self.object.organization
        )
        context["addendum_form"] = ReportAddendumForm()
        context["addenda"] = self.object.addenda.select_related(
            "created_by"
        ).all()
        return context


class ReportCreateView(ReportOrganizationAccessMixin, GenericCreateViewMixin):
    model = Report
    form_class = ReportForm
    template_name = "reports/report_form.html"
    success_url = REPORT_LIST_URL

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["accessible_studies"] = self.accessible_studies_for_creation()
        return kwargs

    def form_valid(self, form):
        study = form.cleaned_data["study"]
        self.require_report_management(study.organization)

        report = form.save(commit=False)

        try:
            self.object = save_report_draft(
                report=report,
                actor=self.request.user,
            )
        except ValidationError as exc:
            form.add_error(None, exc)
            return self.form_invalid(form)

        messages.success(self.request, "Report draft created successfully.")
        return redirect(
            reverse("reports:report_detail", kwargs={"pk": self.object.pk})
        )


class ReportUpdateView(ReportOrganizationAccessMixin, GenericUpdateViewMixin):
    model = Report
    form_class = ReportForm
    template_name = "reports/report_form.html"
    context_object_name = "report"

    def get_queryset(self):
        return self.get_accessible_reports().filter(
            status=Report.Status.DRAFT
        )

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        self.require_report_management(obj.organization)
        return obj

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["accessible_studies"] = self.accessible_studies_for_creation()
        return kwargs

    def form_valid(self, form):
        report = form.save(commit=False)
        self.require_report_management(report.organization)

        try:
            self.object = save_report_draft(
                report=report,
                actor=self.request.user,
            )
        except ValidationError as exc:
            form.add_error(None, exc)
            return self.form_invalid(form)

        messages.success(self.request, "Report draft updated successfully.")
        return redirect(
            reverse("reports:report_detail", kwargs={"pk": self.object.pk})
        )


class ReportFinalizeView(ReportOrganizationAccessMixin, View):
    def post(self, request, pk):
        report = self.get_report_object(pk)
        self.require_report_management(report.organization)

        try:
            finalize_report(report=report, actor=request.user)
        except ValidationError as exc:
            messages.error(request, " ".join(exc.messages))
            return redirect(
                reverse("reports:report_detail", kwargs={"pk": report.pk})
            )

        messages.success(request, "Report finalized successfully.")
        return redirect(
            reverse("reports:report_detail", kwargs={"pk": report.pk})
        )


class ReportAddendumCreateView(ReportOrganizationAccessMixin, View):
    def post(self, request, pk):
        report = self.get_report_object(pk)
        self.require_report_management(report.organization)

        form = ReportAddendumForm(request.POST)

        if not form.is_valid():
            return render(
                request,
                "reports/report_detail.html",
                {
                    "report": report,
                    "can_manage_report": True,
                    "addendum_form": form,
                    "addenda": report.addenda.select_related("created_by").all(),
                },
            )

        try:
            add_report_addendum(
                report=report,
                actor=request.user,
                content=form.cleaned_data["content"],
            )
        except ValidationError as exc:
            form.add_error(None, exc)
            return render(
                request,
                "reports/report_detail.html",
                {
                    "report": report,
                    "can_manage_report": True,
                    "addendum_form": form,
                    "addenda": report.addenda.select_related("created_by").all(),
                },
            )

        messages.success(request, "Report addendum added successfully.")
        return redirect(
            reverse("reports:report_detail", kwargs={"pk": report.pk})
        )