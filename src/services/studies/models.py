
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from src.core.bll import get_action_urls
from src.services.organizations.models import Organization
from src.services.patients.models import Patient
from src.services.doctors.models import Doctor
from src.services.technicians.models import Technician


class Study(models.Model):
    """Clinical imaging examination associated with a patient."""

    class Modality(models.TextChoices):
        CT = "ct", _("CT")
        MRI = "mri", _("MRI")
        XRAY = "xray", _("X-ray")
        ULTRASOUND = "ultrasound", _("Ultrasound")
        PET = "pet", _("PET")
        MAMMOGRAPHY = "mammography", _("Mammography")
        OTHER = "other", _("Other")

    class Priority(models.TextChoices):
        ROUTINE = "routine", _("Routine")
        URGENT = "urgent", _("Urgent")
        STAT = "stat", _("STAT / Emergency")

    class Status(models.TextChoices):
        SCHEDULED = "scheduled", _("Scheduled")
        REGISTERED = "registered", _("Registered")
        IN_PROGRESS = "in_progress", _("In Progress")
        COMPLETED = "completed", _("Completed")
        CANCELLED = "cancelled", _("Cancelled")

    allowed_actions = ["list", "create", "detail", "update", "delete"]
    use_modal = {"create": False, "update": False}

    # Organization and patient
    organization = models.ForeignKey(
        Organization,
        on_delete=models.PROTECT,
        related_name="imaging_studies",
    )
    patient = models.ForeignKey(
        Patient,
        on_delete=models.PROTECT,
        related_name="imaging_studies",
    )

    # Study identity
    accession_number = models.CharField(
        max_length=80,
        help_text=_("Unique study/accession number within this organization."),
    )
    modality = models.CharField(
        max_length=20,
        choices=Modality.choices,
        db_index=True,
    )
    study_description = models.CharField(max_length=255)
    body_region = models.CharField(max_length=150, blank=True)

    # Clinical information
    clinical_indication = models.TextField(
        blank=True,
        help_text=_("Clinical reason for requesting this examination."),
    )
    clinical_notes = models.TextField(blank=True)

    # Staff assignments
    referring_doctor = models.ForeignKey(
        Doctor,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="referred_studies",
    )
    assigned_technician = models.ForeignKey(
        Technician,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="assigned_studies",
    )

    # Scheduling and workflow
    study_date = models.DateTimeField(
        default=timezone.now,
        db_index=True,
    )
    priority = models.CharField(
        max_length=20,
        choices=Priority.choices,
        default=Priority.ROUTINE,
        db_index=True,
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.REGISTERED,
        db_index=True,
    )

    # Contrast information; does not imply a clinical interpretation.
    contrast_used = models.BooleanField(default=False)
    contrast_details = models.CharField(max_length=255, blank=True)

    # Cancellation is a retained clinical event, not physical deletion.
    cancellation_reason = models.TextField(blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    cancelled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="studies_cancelled",
    )

    # Audit information
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="studies_created",
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="studies_updated",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-study_date", "-created_at"]
        verbose_name = _("Imaging Study")
        verbose_name_plural = _("Imaging Studies")
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "accession_number"],
                name="uniq_study_accession_per_org",
            ),
        ]
        indexes = [
            models.Index(
                fields=["organization", "status", "study_date"],
                name="study_org_status_date_idx",
            ),
            models.Index(
                fields=["organization", "modality", "study_date"],
                name="study_org_mod_date_idx",
            ),
            models.Index(
                fields=["patient", "study_date"],
                name="study_patient_date_idx",
            ),
            models.Index(
                fields=["organization", "priority", "status"],
                name="study_org_priority_idx",
            ),
        ]

    def __str__(self):
        return f"{self.accession_number} - {self.patient.full_name}"

    @property
    def is_active(self):
        return self.status != self.Status.CANCELLED

    @property
    def get_display_fields(self):
        return [
            "accession_number",
            "patient",
            "modality",
            "study_description",
            "body_region",
            "study_date",
            "priority",
            "status",
            "referring_doctor",
            "assigned_technician",
            "created_at",
        ]

    def get_action_urls(self, user):
        return get_action_urls(self, user, isinstance(self, type))

    def clean(self):
        super().clean()

        self.accession_number = (self.accession_number or "").strip().upper()
        self.study_description = (self.study_description or "").strip()
        self.body_region = (self.body_region or "").strip()

        errors = {}

        if not self.accession_number:
            errors["accession_number"] = _("Accession number is required.")

        if not self.study_description:
            errors["study_description"] = _("Study description is required.")

        if self.organization_id and self.patient_id:
            if self.patient.organization_id != self.organization_id:
                errors["patient"] = _(
                    "The selected patient does not belong to this organization."
                )

        if self.organization_id and self.referring_doctor_id:
            if self.referring_doctor.organization_id != self.organization_id:
                errors["referring_doctor"] = _(
                    "The referring doctor must belong to this organization."
                )

        if self.organization_id and self.assigned_technician_id:
            if self.assigned_technician.organization_id != self.organization_id:
                errors["assigned_technician"] = _(
                    "The assigned technician must belong to this organization."
                )

            elif (
                self.modality
                and self.modality not in (self.assigned_technician.modalities or [])
                and "other" not in (self.assigned_technician.modalities or [])
            ):
                errors["assigned_technician"] = _(
                    "The technician is not registered for this imaging modality."
                )

        if self.contrast_used is False and self.contrast_details:
            errors["contrast_details"] = _(
                "Contrast details cannot be entered when contrast was not used."
            )

        if self.status == self.Status.CANCELLED and not self.cancellation_reason:
            # Existing cancelled records may retain their original reason.
            if self.pk is None:
                errors["cancellation_reason"] = _(
                    "A cancellation reason is required."
                )

        if errors:
            raise ValidationError(errors)
