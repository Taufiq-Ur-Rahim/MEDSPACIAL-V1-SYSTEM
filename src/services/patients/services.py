from django.db import transaction

from .models import Patient


@transaction.atomic
def save_patient(*, patient: Patient, actor):
    """
    Create or update a patient record.

    The actor is assigned as created_by only when the patient
    is first created. Existing attribution is preserved on updates.
    """
    if patient.pk is None:
        patient.created_by = actor

    patient.full_clean()
    patient.save()

    return patient


@transaction.atomic
def deactivate_patient(*, patient: Patient):
    """
    Deactivate a patient without physically deleting the record.

    Keeping the record preserves its references for future
    clinical records and imaging studies.
    """
    patient.status = Patient.Status.INACTIVE
    patient.full_clean()
    patient.save(update_fields=["status", "updated_at"])

    return patient
