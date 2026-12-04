
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from .models import Study


@transaction.atomic
def save_study(*, study: Study, actor):
    """Validate and create/update a clinical imaging study."""

    is_new = study.pk is None

    if is_new:
        if study.patient.status != study.patient.Status.ACTIVE:
            raise ValidationError("A new study cannot be registered for an inactive patient.")

        if not study.organization.is_active:
            raise ValidationError("Studies cannot be registered for an inactive organization.")

        study.created_by = actor

    else:
        previous = Study.objects.select_for_update().get(pk=study.pk)

        if previous.status == Study.Status.CANCELLED:
            raise ValidationError("A cancelled study cannot be modified.")

        if previous.organization_id != study.organization_id:
            raise ValidationError("A study cannot be moved to another organization.")

        if previous.patient_id != study.patient_id:
            raise ValidationError("The patient linked to an existing study cannot be changed.")

        if (
            study.referring_doctor_id != previous.referring_doctor_id
            and study.referring_doctor
            and study.referring_doctor.status != study.referring_doctor.Status.ACTIVE
        ):
            raise ValidationError("The selected referring doctor is inactive.")

        if (
            study.assigned_technician_id != previous.assigned_technician_id
            and study.assigned_technician
            and study.assigned_technician.status != study.assigned_technician.Status.ACTIVE
        ):
            raise ValidationError("The selected technician is inactive.")

    if study.referring_doctor and study.referring_doctor.status != study.referring_doctor.Status.ACTIVE:
        raise ValidationError("The selected referring doctor is inactive.")

    if study.assigned_technician and study.assigned_technician.status != study.assigned_technician.Status.ACTIVE:
        raise ValidationError("The selected technician is inactive.")

    study.updated_by = actor
    study.full_clean()
    study.save()

    return study


@transaction.atomic
def cancel_study(*, study: Study, actor, reason: str):
    """Cancel a study without deleting its clinical history."""

    study = Study.objects.select_for_update().get(pk=study.pk)

    if study.status == Study.Status.CANCELLED:
        return study

    reason = (reason or "").strip()
    if not reason:
        raise ValidationError({"cancellation_reason": "A cancellation reason is required."})

    study.status = Study.Status.CANCELLED
    study.cancellation_reason = reason
    study.cancelled_at = timezone.now()
    study.cancelled_by = actor
    study.updated_by = actor

    study.full_clean()
    study.save(
        update_fields=[
            "status",
            "cancellation_reason",
            "cancelled_at",
            "cancelled_by",
            "updated_by",
            "updated_at",
        ]
    )

    return study
