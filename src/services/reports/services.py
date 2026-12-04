from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from src.services.studies.models import Study

from .models import Report, ReportAddendum


@transaction.atomic
def save_report_draft(*, report: Report, actor):
    """Create or update a draft. Finalized reports are immutable."""

    is_new = report.pk is None

    if is_new:
        study = Study.objects.select_for_update().get(pk=report.study_id)

        if study.status == Study.Status.CANCELLED:
            raise ValidationError("A report cannot be created for a cancelled Study.")

        if Report.objects.filter(study=study).exists():
            raise ValidationError("A report already exists for this Study.")

        report.organization = study.organization
        report.report_number = f"RPT-{study.accession_number}"
        report.created_by = actor

    else:
        previous = Report.objects.select_for_update().get(pk=report.pk)

        if previous.status == Report.Status.FINAL:
            raise ValidationError(
                "This report is finalized and cannot be edited. "
                "Use an addendum for corrections."
            )

        if previous.study_id != report.study_id:
            raise ValidationError("A report cannot be moved to another Study.")

        if previous.organization_id != report.organization_id:
            raise ValidationError("A report cannot be moved to another organization.")

        report.created_by = previous.created_by

    if report.study.status == Study.Status.CANCELLED:
        raise ValidationError("A report cannot be saved for a cancelled Study.")

    report.status = Report.Status.DRAFT
    report.finalized_by = None
    report.finalized_at = None
    report.updated_by = actor

    report.full_clean()
    report.save()

    return report


@transaction.atomic
def finalize_report(*, report: Report, actor):
    """Finalize a draft report after validating its Study and content."""

    report = (
        Report.objects.select_for_update()
        .select_related("study")
        .get(pk=report.pk)
    )

    if report.status == Report.Status.FINAL:
        raise ValidationError("This report has already been finalized.")

    if report.study.status != Study.Status.COMPLETED:
        raise ValidationError(
            "The Study must be marked Completed before its report can be finalized."
        )

    if not (report.findings or "").strip():
        raise ValidationError("Findings are required before finalization.")

    if not (report.impression or "").strip():
        raise ValidationError("Impression is required before finalization.")

    report.status = Report.Status.FINAL
    report.finalized_by = actor
    report.finalized_at = timezone.now()
    report.updated_by = actor

    report.full_clean()
    report.save(
        update_fields=[
            "status",
            "finalized_by",
            "finalized_at",
            "updated_by",
            "updated_at",
        ]
    )

    return report


@transaction.atomic
def add_report_addendum(*, report: Report, actor, content: str):
    """Append a correction without modifying the finalized report."""

    report = Report.objects.select_for_update().get(pk=report.pk)

    if report.status != Report.Status.FINAL:
        raise ValidationError("An addendum can only be added to a finalized report.")

    content = (content or "").strip()

    if not content:
        raise ValidationError("Addendum content is required.")

    addendum = ReportAddendum(
        report=report,
        content=content,
        created_by=actor,
    )
    addendum.full_clean()
    addendum.save()

    return addendum