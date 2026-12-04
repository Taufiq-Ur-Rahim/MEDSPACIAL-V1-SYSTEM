
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.http import HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy

from .filters import StudyFilter
from .forms import StudyForm, StudyCancellationForm
from .mixins import (
    StudyOrganizationAccessMixin,
    GenericListViewMixin,
    GenericDetailViewMixin,
    GenericCreateViewMixin,
    GenericUpdateViewMixin,
    GenericDeleteViewMixin,
)
from .models import Study
from .services import save_study, cancel_study


STUDY_LIST_URL = reverse_lazy("studies:study_list")


class StudyListView(StudyOrganizationAccessMixin, GenericListViewMixin):
    model = Study
    form_class = StudyForm
    filter_class = StudyFilter
    template_name = "studies/study_list.html"
    context_object_name = "studies"
    paginated_items = 20

    def get_queryset(self):
        queryset = super().get_queryset().order_by("-study_date", "-created_at")
        self.filter = StudyFilter(self.request.GET, queryset=queryset)
        return self.filter.qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["filter_form"] = self.filter.form
        context["studies"] = context["object_list"]
        return context


class StudyDetailView(StudyOrganizationAccessMixin, GenericDetailViewMixin):
    model = Study
    template_name = "studies/study_detail.html"
    context_object_name = "study"

    def get_object(self, queryset=None):
        queryset = queryset if queryset is not None else self.get_queryset()
        return get_object_or_404(queryset, pk=self.kwargs["pk"])


class StudyCreateView(StudyOrganizationAccessMixin, GenericCreateViewMixin):
    model = Study
    form_class = StudyForm
    template_name = "studies/study_form.html"
    success_url = STUDY_LIST_URL

    def form_valid(self, form):
        organization = form.cleaned_data["organization"]
        self.require_study_management(organization)

        try:
            self.object = save_study(
                study=form.save(commit=False),
                actor=self.request.user,
            )
        except ValidationError as exc:
            form.add_error(None, exc)
            return self.form_invalid(form)

        messages.success(self.request, "Imaging study registered successfully.")
        return redirect(self.get_success_url())

    def get_success_url(self):
        return self.success_url


class StudyUpdateView(StudyOrganizationAccessMixin, GenericUpdateViewMixin):
    model = Study
    form_class = StudyForm
    template_name = "studies/study_form.html"
    context_object_name = "study"
    success_url = STUDY_LIST_URL

    def get_object(self, queryset=None):
        queryset = queryset if queryset is not None else self.get_queryset()
        study = get_object_or_404(queryset, pk=self.kwargs["pk"])
        self.require_study_management(study.organization)
        return study

    def form_valid(self, form):
        study = form.save(commit=False)
        self.require_study_management(study.organization)

        try:
            self.object = save_study(study=study, actor=self.request.user)
        except ValidationError as exc:
            form.add_error(None, exc)
            return self.form_invalid(form)

        messages.success(self.request, "Study information updated successfully.")
        return redirect(self.get_success_url())

    def get_success_url(self):
        return self.success_url


class StudyDeleteView(
    StudyOrganizationAccessMixin,
    GenericDeleteViewMixin,
):
    """Confirmation and cancellation endpoint; never physically deletes."""

    model = Study
    template_name = "studies/study_confirm_cancel.html"
    context_object_name = "study"
    success_url = STUDY_LIST_URL

    def get_object(self):
        study = get_object_or_404(
            self.get_queryset(),
            pk=self.kwargs["pk"],
        )
        self.require_study_management(study.organization)
        return study

    def get(self, request, *args, **kwargs):
        self.object = self.get_object()
        return render(
            request,
            self.template_name,
            {
                "study": self.object,
                "form": StudyCancellationForm(),
            },
        )

    def post(self, request, *args, **kwargs):
        study = self.get_object()
        form = StudyCancellationForm(request.POST)

        if not form.is_valid():
            return render(
                request,
                self.template_name,
                {"study": study, "form": form},
            )

        try:
            cancel_study(
                study=study,
                actor=request.user,
                reason=form.cleaned_data["cancellation_reason"],
            )
        except ValidationError as exc:
            form.add_error(None, exc)
            return render(
                request,
                self.template_name,
                {"study": study, "form": form},
            )

        messages.success(request, "Study cancelled. Its clinical history has been retained.")
        return redirect(self.success_url)
