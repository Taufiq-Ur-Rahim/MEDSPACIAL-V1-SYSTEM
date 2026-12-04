import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files.storage import FileSystemStorage
from django.db import models
from django.utils.translation import gettext_lazy as _

from src.services.organizations.models import Organization
from src.services.studies.models import Study

from .storage import get_imaging_storage


def dicom_upload_path(instance, filename):
    """
    Generate a non-identifying storage path.
    Never use the original DICOM filename as the stored filename.
    """
    return (
        f"organizations/{instance.organization_id}/"
        f"studies/{instance.series.study_id}/"
        f"series/{instance.series_id}/"
        f"{uuid.uuid4().hex}.dcm"
    )


class ImagingSeries(models.Model):
    class ImportStatus(models.TextChoices):
        RECEIVED = "received", _("Received")
        VALIDATING = "validating", _("Validating")
        READY = "ready", _("Ready for Processing")
        FAILED = "failed", _("Import Failed")

    organization = models.ForeignKey(
        Organization,
        on_delete=models.PROTECT,
        related_name="imaging_series",
    )

    study = models.ForeignKey(
        Study,
        on_delete=models.PROTECT,
        related_name="imaging_series",
    )

    # DICOM identifiers
    study_instance_uid = models.CharField(max_length=64, db_index=True)
    series_instance_uid = models.CharField(max_length=64)

    modality = models.CharField(max_length=16, db_index=True)
    series_number = models.PositiveIntegerField(null=True, blank=True)
    series_description = models.CharField(max_length=255, blank=True)

    # Geometry required for future volume reconstruction.
    rows = models.PositiveIntegerField(null=True, blank=True)
    columns = models.PositiveIntegerField(null=True, blank=True)

    pixel_spacing = models.JSONField(null=True, blank=True)
    image_orientation_patient = models.JSONField(null=True, blank=True)
    image_position_patient = models.JSONField(null=True, blank=True)

    slice_thickness = models.FloatField(null=True, blank=True)
    spacing_between_slices = models.FloatField(null=True, blank=True)

    frame_of_reference_uid = models.CharField(
        max_length=64,
        blank=True,
    )

    # Import lifecycle
    import_status = models.CharField(
        max_length=20,
        choices=ImportStatus.choices,
        default=ImportStatus.RECEIVED,
        db_index=True,
    )

    import_error = models.TextField(blank=True)

    instance_count = models.PositiveIntegerField(default=0)
    total_size_bytes = models.PositiveBigIntegerField(default=0)

    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="imaging_series_uploaded",
    )

    uploaded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-uploaded_at"]
        verbose_name = _("Imaging Series")
        verbose_name_plural = _("Imaging Series")

        constraints = [
            models.UniqueConstraint(
                fields=["organization", "series_instance_uid"],
                name="uniq_imaging_series_uid_org",
            ),
        ]

        indexes = [
            models.Index(
                fields=["organization", "import_status", "uploaded_at"],
                name="img_org_status_date_idx",
            ),
            models.Index(
                fields=["study", "modality"],
                name="img_study_modality_idx",
            ),
        ]

    def __str__(self):
        return (
            f"{self.series_description or self.modality} "
            f"({self.series_instance_uid})"
        )

    def clean(self):
        super().clean()

        if self.study_id and self.organization_id:
            if self.study.organization_id != self.organization_id:
                raise ValidationError({
                    "organization": _(
                        "The series organization must match the Study organization."
                    )
                })

        if self.study_id and self.study.status == Study.Status.CANCELLED:
            raise ValidationError({
                "study": _("Imaging cannot be added to a cancelled Study.")
            })


class ImagingInstance(models.Model):
    organization = models.ForeignKey(
        Organization,
        on_delete=models.PROTECT,
        related_name="imaging_instances",
    )

    series = models.ForeignKey(
        ImagingSeries,
        on_delete=models.PROTECT,
        related_name="instances",
    )

    # Original DICOM file, stored privately.
    file = models.FileField(
        upload_to=dicom_upload_path,
        storage=get_imaging_storage(),
        max_length=500,
    )

    sop_instance_uid = models.CharField(max_length=64)
    sop_class_uid = models.CharField(max_length=64, blank=True)

    instance_number = models.IntegerField(null=True, blank=True)

    transfer_syntax_uid = models.CharField(max_length=64, blank=True)

    # Integrity and provenance
    checksum_sha256 = models.CharField(
        max_length=64,
        db_index=True,
    )

    file_size_bytes = models.PositiveBigIntegerField(default=0)

    # Technical metadata needed by future processing.
    rows = models.PositiveIntegerField(null=True, blank=True)
    columns = models.PositiveIntegerField(null=True, blank=True)

    pixel_spacing = models.JSONField(null=True, blank=True)
    image_orientation_patient = models.JSONField(null=True, blank=True)
    image_position_patient = models.JSONField(null=True, blank=True)

    slice_thickness = models.FloatField(null=True, blank=True)

    image_type = models.JSONField(default=list, blank=True)

    # Only a curated, non-identifying metadata subset is stored here.
    metadata = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["instance_number", "created_at"]
        verbose_name = _("DICOM Instance")
        verbose_name_plural = _("DICOM Instances")

        constraints = [
            models.UniqueConstraint(
                fields=["organization", "sop_instance_uid"],
                name="uniq_dicom_sop_uid_org",
            ),
        ]

        indexes = [
            models.Index(
                fields=["series", "instance_number"],
                name="img_instance_order_idx",
            ),
        ]

    def __str__(self):
        return f"DICOM Instance {self.instance_number or self.pk}"

    def clean(self):
        super().clean()

        if self.series_id and self.organization_id:
            if self.series.organization_id != self.organization_id:
                raise ValidationError({
                    "organization": _(
                        "The instance organization must match its series."
                    )
                })