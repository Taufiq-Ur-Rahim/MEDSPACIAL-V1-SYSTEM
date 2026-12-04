from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from src.services.organizations.models import Organization
from src.services.studies.models import Study


class Report(models.Model):
    """A clinical report associated with exactly one imaging Study."""

    class Status(models.TextChoices):
        DRAFT = "draft", _("Draft")
        FINAL = "final", _("Final")

    organization = models.ForeignKey(
        Organization,
        on_delete=models.PROTECT,
        related_name="imaging_reports",
    )
    study = models.OneToOneField(
        Study,
        on_delete=models.PROTECT,
        related_name="report",
    )

    report_number = models.CharField(max_length=100, db_index=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
        db_index=True,
    )

    # Report content
    clinical_history = models.TextField(blank=True)
    technique = models.TextField(blank=True)
    comparison = models.TextField(blank=True)
    findings = models.TextField()
    impression = models.TextField()
    recommendations = models.TextField(blank=True)
    report_notes = models.TextField(blank=True)

    # Authorship and lifecycle
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reports_created",
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reports_updated",
    )
    finalized_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reports_finalized",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    finalized_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("Imaging Report")
        verbose_name_plural = _("Imaging Reports")
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "report_number"],
                name="uniq_report_number_per_org",
            ),
        ]
        indexes = [
            models.Index(
                fields=["organization", "status", "created_at"],
                name="report_org_status_date_idx",
            ),
            models.Index(
                fields=["organization", "created_at"],
                name="report_org_created_idx",
            ),
        ]

    def __str__(self):
        return f"{self.report_number} - {self.study.accession_number}"

    @property
    def patient(self):
        return self.study.patient

    @property
    def is_final(self):
        return self.status == self.Status.FINAL

    def clean(self):
        super().clean()
        errors = {}

        if self.study_id and self.organization_id:
            if self.study.organization_id != self.organization_id:
                errors["organization"] = _(
                    "The report and Study must belong to the same organization."
                )

        if self.study_id and self.study.status == Study.Status.CANCELLED:
            errors["study"] = _(
                "A report cannot be created for a cancelled Study."
            )

        if self.status == self.Status.FINAL:
            if not self.finalized_at:
                errors["finalized_at"] = _(
                    "A finalized report must have a finalization timestamp."
                )
            if not self.finalized_by_id:
                errors["finalized_by"] = _(
                    "A finalized report must identify the finalizing user."
                )

        if errors:
            raise ValidationError(errors)


class ReportAddendum(models.Model):
    """
    Append-only correction or supplementary note for a finalized report.

    Addenda do not overwrite the signed report content.
    """

    report = models.ForeignKey(
        Report,
        on_delete=models.PROTECT,
        related_name="addenda",
    )
    content = models.TextField()
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="report_addenda_created",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
        verbose_name = _("Report Addendum")
        verbose_name_plural = _("Report Addenda")

    def __str__(self):
        return f"Addendum for {self.report.report_number}"

    def clean(self):
        super().clean()
        if self.report_id and self.report.status != Report.Status.FINAL:
            raise ValidationError(
                _("Addenda can only be added to finalized reports.")
            )
        if not (self.content or "").strip():
            raise ValidationError({"content": _("Addendum content is required.")})