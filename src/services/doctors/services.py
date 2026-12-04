from django.core.exceptions import ValidationError
from django.db import transaction

from .models import Doctor


@transaction.atomic
def save_doctor(*, doctor, actor):
    """Validate and persist a doctor profile; actor is always server supplied."""
    if not doctor.pk:
        doctor.created_by = actor
    doctor.full_clean()
    doctor.save()
    return doctor


@transaction.atomic
def deactivate_doctor(*, doctor):
    """Deactivate rather than physically erase a professional record."""
    doctor.status = Doctor.Status.INACTIVE
    doctor.full_clean()
    doctor.save(update_fields=["status", "updated_at"])
    return doctor
