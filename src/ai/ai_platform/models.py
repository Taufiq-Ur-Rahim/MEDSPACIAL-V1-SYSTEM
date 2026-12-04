
import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from src.services.organizations.models import Organization
from src.services.studies.models import Study
from src.services.imaging.models import ImagingSeries


class AIModel(models.Model):
    """A registered AI model independent of a particular version."""

    key = models.SlugField(max_length=100, unique=True)
    name = models.CharField(max_length=180)
    description = models.TextField(blank=True)

    provider = models.CharField(
        max_length=120,
        blank=True,
        help_text=_("Model publisher or maintainer."),
    )

    is_active = models.BooleanField(default=True, db_index=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ai_models_registered",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        verbose_name = _("AI Model")
        verbose_name_plural = _("AI Models")

    def __str__(self):
        return f"{self.name} ({self.key})"


class AIModelVersion(models.Model):
    """A reproducible, configured version of a registered model."""

    class Modality(models.TextChoices):
        CT = "ct", _("CT")
        MRI = "mri", _("MRI")
        XRAY = "xray", _("X-ray")
        OTHER = "other", _("Other")

    class TaskType(models.TextChoices):
        SEGMENTATION = "segmentation", _("Segmentation")
        CLASSIFICATION = "classification", _("Classification")
        DETECTION = "detection", _("Detection")
        RECONSTRUCTION = "reconstruction", _("Reconstruction")
        OTHER = "other", _("Other")

    model = models.ForeignKey(
        AIModel,
        on_delete=models.PROTECT,
        related_name="versions",
    )

    version = models.CharField(max_length=80)

    modality = models.CharField(
        max_length=20,
        choices=Modality.choices,
        db_index=True,
    )

    task_type = models.CharField(
        max_length=30,
        choices=TaskType.choices,
        db_index=True,
    )

    framework = models.CharField(max_length=100, blank=True)

    # A private local path or configured storage identifier.
    # Do not store model weights in the database.
    weights_location = models.CharField(max_length=500, blank=True)

    weights_checksum = models.CharField(max_length=128, blank=True)

    supported_anatomy = models.JSONField(default=list, blank=True)
    capabilities = models.JSONField(default=list, blank=True)
    configuration = models.JSONField(default=dict, blank=True)

    license_name = models.CharField(max_length=180, blank=True)
    license_url = models.URLField(blank=True)

    is_default = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True, db_index=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["model__name", "-created_at"]
        verbose_name = _("AI Model Version")
        verbose_name_plural = _("AI Model Versions")

        constraints = [
            models.UniqueConstraint(
                fields=["model", "version"],
                name="uniq_ai_model_version",
            ),
        ]

        indexes = [
            models.Index(
                fields=["modality", "task_type", "is_active"],
                name="ai_version_compat_idx",
            ),
        ]

    def __str__(self):
        return f"{self.model.key}:{self.version}"

    def clean(self):
        super().clean()

        if self.is_default and not self.is_active:
            raise ValidationError({
                "is_default": _("An inactive version cannot be the default.")
            })


class ProcessingJob(models.Model):
    """Tracks one AI processing execution for a clinical Study."""

    class Status(models.TextChoices):
        PENDING = "pending", _("Pending")
        QUEUED = "queued", _("Queued")
        RUNNING = "running", _("Running")
        SUCCEEDED = "succeeded", _("Succeeded")
        FAILED = "failed", _("Failed")
        CANCELLED = "cancelled", _("Cancelled")

    class Priority(models.TextChoices):
        LOW = "low", _("Low")
        NORMAL = "normal", _("Normal")
        HIGH = "high", _("High")

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    organization = models.ForeignKey(
        Organization,
        on_delete=models.PROTECT,
        related_name="ai_processing_jobs",
    )

    study = models.ForeignKey(
        Study,
        on_delete=models.PROTECT,
        related_name="ai_processing_jobs",
    )

    imaging_series = models.ForeignKey(
        ImagingSeries,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="ai_processing_jobs",
    )

    model_version = models.ForeignKey(
        AIModelVersion,
        on_delete=models.PROTECT,
        related_name="processing_jobs",
    )

    pipeline_key = models.CharField(max_length=120, db_index=True)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )

    priority = models.CharField(
        max_length=20,
        choices=Priority.choices,
        default=Priority.NORMAL,
        db_index=True,
    )

    progress = models.PositiveSmallIntegerField(default=0)

    parameters = models.JSONField(default=dict, blank=True)
    input_metadata = models.JSONField(default=dict, blank=True)
    result_summary = models.JSONField(default=dict, blank=True)

    failure_code = models.CharField(max_length=100, blank=True)
    failure_message = models.TextField(blank=True)

    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ai_jobs_requested",
    )

    cancelled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ai_jobs_cancelled",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("AI Processing Job")
        verbose_name_plural = _("AI Processing Jobs")

        indexes = [
            models.Index(
                fields=["organization", "status", "created_at"],
                name="ai_job_org_status_idx",
            ),
            models.Index(
                fields=["study", "created_at"],
                name="ai_job_study_date_idx",
            ),
            models.Index(
                fields=["status", "priority", "created_at"],
                name="ai_job_queue_idx",
            ),
        ]

    def __str__(self):
        return f"AI Job {self.pk} - {self.status}"

    def clean(self):
        super().clean()

        errors = {}

        if self.study_id and self.organization_id:
            if self.study.organization_id != self.organization_id:
                errors["organization"] = _(
                    "The job and Study must belong to the same organization."
                )

        if self.imaging_series_id and self.study_id:
            if self.imaging_series.study_id != self.study_id:
                errors["imaging_series"] = _(
                    "The imaging series must belong to the selected Study."
                )

            if self.imaging_series.organization_id != self.organization_id:
                errors["imaging_series"] = _(
                    "The imaging series must belong to the same organization."
                )

        if self.study_id and self.model_version_id:
            if self.study.modality != self.model_version.modality:
                errors["model_version"] = _(
                    "The model modality does not match the Study modality."
                )

        if errors:
            raise ValidationError(errors)

    def _save_state(self):
        self.updated_at = timezone.now()
        self.save()

    def mark_queued(self):
        if self.status != self.Status.PENDING:
            raise ValidationError(_("Only pending jobs can be queued."))

        self.status = self.Status.QUEUED
        self._save_state()

    def mark_started(self):
        if self.status not in (self.Status.PENDING, self.Status.QUEUED):
            raise ValidationError(_("This job cannot be started."))

        self.status = self.Status.RUNNING
        self.started_at = timezone.now()
        self.progress = 0
        self._save_state()

    def update_progress(self, value):
        if self.status != self.Status.RUNNING:
            raise ValidationError(_("Only running jobs can update progress."))

        if not isinstance(value, int) or isinstance(value, bool):
            raise ValidationError(_("Progress must be an integer."))

        if not 0 <= value < 100:
            raise ValidationError(_("Progress must be between 0 and 99."))

        self.progress = value
        self._save_state()

    def mark_succeeded(self, summary=None):
        if self.status != self.Status.RUNNING:
            raise ValidationError(_("Only running jobs can succeed."))

        self.status = self.Status.SUCCEEDED
        self.progress = 100
        self.result_summary = summary or {}
        self.completed_at = timezone.now()
        self.failure_code = ""
        self.failure_message = ""
        self._save_state()

    def mark_failed(self, code, message):
        if self.status not in (
            self.Status.PENDING,
            self.Status.QUEUED,
            self.Status.RUNNING,
        ):
            raise ValidationError(_("This job cannot be marked as failed."))

        self.status = self.Status.FAILED
        self.failure_code = str(code)[:100]
        self.failure_message = str(message)[:10000]
        self.completed_at = timezone.now()
        self._save_state()

    def cancel(self, actor=None):
        if self.status not in (
            self.Status.PENDING,
            self.Status.QUEUED,
            self.Status.RUNNING,
        ):
            raise ValidationError(_("This job cannot be cancelled."))

        self.status = self.Status.CANCELLED
        self.cancelled_by = actor
        self.completed_at = timezone.now()
        self._save_state()


class ProcessingArtifact(models.Model):
    """Metadata for a generated file or result belonging to a job."""

    class ArtifactType(models.TextChoices):
        SEGMENTATION_MASK = "segmentation_mask", _("Segmentation Mask")
        MESH = "mesh", _("3D Mesh")
        METRICS = "metrics", _("Metrics")
        PREVIEW = "preview", _("Preview")
        OTHER = "other", _("Other")

    organization = models.ForeignKey(
        Organization,
        on_delete=models.PROTECT,
        related_name="ai_artifacts",
    )

    study = models.ForeignKey(
        Study,
        on_delete=models.PROTECT,
        related_name="ai_artifacts",
    )

    job = models.ForeignKey(
        ProcessingJob,
        on_delete=models.PROTECT,
        related_name="artifacts",
    )

    artifact_type = models.CharField(
        max_length=30,
        choices=ArtifactType.choices,
        db_index=True,
    )

    name = models.CharField(max_length=180)

    # Private storage key, not a public URL.
    storage_key = models.CharField(max_length=600)

    mime_type = models.CharField(max_length=120, blank=True)
    checksum_sha256 = models.CharField(max_length=64, blank=True)
    size_bytes = models.PositiveBigIntegerField(default=0)

    metadata = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("AI Processing Artifact")
        verbose_name_plural = _("AI Processing Artifacts")

        indexes = [
            models.Index(
                fields=["organization", "study", "artifact_type"],
                name="ai_artifact_org_study_idx",
            ),
        ]

    def __str__(self):
        return f"{self.name} - {self.study_id}"

    def clean(self):
        super().clean()

        if self.job_id:
            if self.organization_id != self.job.organization_id:
                raise ValidationError({
                    "organization": _("Artifact organization must match its job.")
                })

            if self.study_id != self.job.study_id:
                raise ValidationError({
                    "study": _("Artifact Study must match its job.")
                })


class ModelEvaluation(models.Model):
    """Measured evaluation results for a specific model version."""

    model_version = models.ForeignKey(
        AIModelVersion,
        on_delete=models.PROTECT,
        related_name="evaluations",
    )

    dataset_name = models.CharField(max_length=180)
    dataset_version = models.CharField(max_length=100, blank=True)

    modality = models.CharField(
        max_length=20,
        choices=AIModelVersion.Modality.choices,
    )

    metrics = models.JSONField(
        default=dict,
        help_text=_("Measured metrics with documented definitions."),
    )

    sample_count = models.PositiveIntegerField(default=0)

    evaluation_environment = models.JSONField(default=dict, blank=True)
    notes = models.TextField(blank=True)

    evaluated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ai_model_evaluations",
    )

    evaluated_at = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-evaluated_at"]
        verbose_name = _("Model Evaluation")
        verbose_name_plural = _("Model Evaluations")

        indexes = [
            models.Index(
                fields=["model_version", "modality", "evaluated_at"],
                name="ai_eval_version_date_idx",
            ),
        ]

    def __str__(self):
        return f"{self.model_version} - {self.dataset_name}"

    def clean(self):
        super().clean()

        if self.model_version_id and self.modality != self.model_version.modality:
            raise ValidationError({
                "modality": _("Evaluation modality must match the model version.")
            })
