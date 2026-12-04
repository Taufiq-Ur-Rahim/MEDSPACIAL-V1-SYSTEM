
from django.core.exceptions import ValidationError
from django.db import transaction

from ..contracts import PipelineContext
from ..exceptions import PipelineExecutionError
from ..models import (
    ProcessingArtifact,
    ProcessingJob,
)


class InferenceDispatcher:
    """Executes a registered pipeline for a persisted processing job."""

    def __init__(self, pipeline_registry):
        self.pipeline_registry = pipeline_registry

    def _report_progress(self, job_id, value):
        with transaction.atomic():
            job = ProcessingJob.objects.select_for_update().get(
                pk=job_id,
            )
            job.update_progress(value)

    def execute(self, job_id):
        job = (
            ProcessingJob.objects
            .select_related(
                "organization",
                "study",
                "imaging_series",
                "model_version",
                "model_version__model",
            )
            .get(pk=job_id)
        )

        pipeline = self.pipeline_registry.get(job.pipeline_key)

        context = PipelineContext(
            job=job,
            study=job.study,
            imaging_series=job.imaging_series,
            parameters=job.parameters,
            report_progress=lambda value: self._report_progress(
                job.pk,
                value,
            ),
        )

        # Validate before changing the job state.
        pipeline.validate(context)

        # Lock and claim the job so another worker cannot start it.
        with transaction.atomic():
            locked_job = ProcessingJob.objects.select_for_update().get(
                pk=job.pk,
            )

            if locked_job.status not in (
                ProcessingJob.Status.PENDING,
                ProcessingJob.Status.QUEUED,
            ):
                raise ValidationError(
                    "This processing job is not available for execution."
                )

            locked_job.mark_started()

        try:
            result = pipeline.run(context)

            if result is None:
                raise PipelineExecutionError(
                    "The pipeline returned no result."
                )

            with transaction.atomic():
                locked_job = ProcessingJob.objects.select_for_update().get(
                    pk=job.pk,
                )

                for artifact_spec in result.artifacts:
                    artifact = ProcessingArtifact(
                        organization=locked_job.organization,
                        study=locked_job.study,
                        job=locked_job,
                        artifact_type=artifact_spec.artifact_type,
                        name=artifact_spec.name,
                        storage_key=artifact_spec.storage_key,
                        mime_type=artifact_spec.mime_type,
                        checksum_sha256=artifact_spec.checksum_sha256,
                        size_bytes=artifact_spec.size_bytes,
                        metadata=artifact_spec.metadata,
                    )

                    artifact.full_clean()
                    artifact.save()

                locked_job.mark_succeeded(
                    summary=result.summary,
                )

            return ProcessingJob.objects.get(pk=job.pk)

        except Exception as exc:
            with transaction.atomic():
                failed_job = ProcessingJob.objects.select_for_update().get(
                    pk=job.pk,
                )

                if failed_job.status == ProcessingJob.Status.RUNNING:
                    failed_job.mark_failed(
                        code=exc.__class__.__name__,
                        message=str(exc),
                    )

            if isinstance(exc, PipelineExecutionError):
                raise

            raise PipelineExecutionError(
                f"Pipeline execution failed: {exc}"
            ) from exc
