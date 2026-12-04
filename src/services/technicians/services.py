from django.db import transaction

from .models import Technician


@transaction.atomic
def save_technician(*, technician, actor):
    if not technician.pk:
        technician.created_by = actor
    technician.full_clean()
    technician.save()
    return technician


@transaction.atomic
def deactivate_technician(*, technician):
    technician.status = Technician.Status.INACTIVE
    technician.full_clean()
    technician.save(update_fields=["status", "updated_at"])
    return technician
