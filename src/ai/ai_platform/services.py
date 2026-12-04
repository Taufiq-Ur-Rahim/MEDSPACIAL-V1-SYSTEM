
from django.core.exceptions import ValidationError
from django.db import transaction

from .models import (
    AIModelVersion,
    ProcessingJob,
)


@transaction.atomic
def create_processing_job(
    *,
    organization,
    study,
    model_version,
    pipeline_key,
    requested_by=None,
    imaging_series=None,
    parameters=None,
    priority=ProcessingJob.Priority.NORMAL,
):
    """
    Create a validated processing job.

    Authorization must be checked by the calling view/API before
    invoking this service.
    """

    if not isinstance(model_version, AIModelVersion):
        raise ValidationError("A valid AI model version is required.")

    job = ProcessingJob(
        organization=organization,
        study=study,
        model_version=model_version,
        pipeline_key=pipeline_key,
        requested_by=requested_by,
        imaging_series=imaging_series,
        parameters=parameters or {},
        priority=priority,
    )

    job.full_clean()
    job.save()

    return job


def get_organization_jobs(organization):
    """Return jobs belonging only to the supplied organization."""

    return (
        ProcessingJob.objects.filter(
            organization=organization,
        )
        .select_related(
            "study",
            "study__patient",
            "model_version",
            "model_version__model",
            "imaging_series",
            "requested_by",
        )
        .prefetch_related("artifacts")
    )


def get_organization_job(organization, job_id):
    """Retrieve a job without allowing cross-organization access."""

    return (
        get_organization_jobs(organization)
        .filter(pk=job_id)
        .first()
    )


@transaction.atomic
def queue_processing_job(job):
    """Move a pending job into the queue."""

    locked_job = ProcessingJob.objects.select_for_update().get(
        pk=job.pk,
    )

    locked_job.mark_queued()

    return locked_job


@transaction.atomic
def cancel_processing_job(job_id, organization, actor=None):
    """Cancel a job only within its owning organization."""

    job = ProcessingJob.objects.select_for_update().filter(
        pk=job_id,
        organization=organization,
    ).first()

    if job is None:
        return None

    job.cancel(actor=actor)

    return job
