from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils.translation import gettext_lazy as _

from src.core.bll import get_action_urls
from src.services.organizations.models import Organization


class Technician(models.Model):
    """An imaging/technical professional assigned to one organization."""

    class Status(models.TextChoices):
        ACTIVE = "active", _("Active")
        INACTIVE = "inactive", _("Inactive")
        SUSPENDED = "suspended", _("Suspended")

    class Modality(models.TextChoices):
        CT = "ct", _("CT")
        MRI = "mri", _("MRI")
        XRAY = "xray", _("X-ray")
        ULTRASOUND = "ultrasound", _("Ultrasound")
        PET = "pet", _("PET")
        MAMMOGRAPHY = "mammography", _("Mammography")
        OTHER = "other", _("Other")

    allowed_actions = ["list", "create", "detail", "update", "delete"]
    use_modal = {"create": False, "update": False}

    organization = models.ForeignKey(
        Organization,
        on_delete=models.PROTECT,
        related_name="technicians",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="technician_profiles",
    )

    first_name = models.CharField(max_length=120)
    last_name = models.CharField(max_length=120, blank=True)
    email = models.EmailField(blank=True)
    phone_number = models.CharField(max_length=30, blank=True)

    employee_id = models.CharField(max_length=100, blank=True)
    qualification = models.TextField(blank=True)
    certification = models.CharField(max_length=200, blank=True)
    certification_number = models.CharField(max_length=120, blank=True)
    department = models.CharField(max_length=150, blank=True, db_index=True)
    designation = models.CharField(max_length=150, blank=True)
    years_of_experience = models.PositiveSmallIntegerField(default=0)
    modalities = models.JSONField(default=list, blank=True)
    biography = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
        db_index=True,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="technician_profiles_created",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["first_name", "last_name"]
        verbose_name = _("Imaging Technician")
        verbose_name_plural = _("Imaging Technicians")
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "user"],
                condition=Q(user__isnull=False),
                name="uniq_technician_user_per_org",
            ),
            models.UniqueConstraint(
                fields=["organization", "employee_id"],
                condition=~Q(employee_id=""),
                name="uniq_technician_emp_per_org",
            ),
        ]
        indexes = [
            models.Index(fields=["organization", "status"]),
            models.Index(fields=["organization", "department"]),
        ]

    def __str__(self):
        return self.full_name

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def is_active(self):
        return self.status == self.Status.ACTIVE

    @property
    def get_display_fields(self):
        return [
            "full_name", "employee_id", "qualification", "certification",
            "department", "designation", "years_of_experience",
            "modalities", "email", "phone_number", "status", "created_at",
        ]

    def get_action_urls(self, user):
        return get_action_urls(self, user, isinstance(self, type))

    def clean(self):
        super().clean()
        self.first_name = (self.first_name or "").strip()
        self.last_name = (self.last_name or "").strip()
        self.employee_id = (self.employee_id or "").strip().upper()
        self.email = (self.email or "").strip().lower()
        allowed = {choice for choice, _ in self.Modality.choices}
        invalid = set(self.modalities or []) - allowed
        if invalid:
            from django.core.exceptions import ValidationError
            raise ValidationError({"modalities": _("Unsupported imaging modality selected.")})
        if self.years_of_experience is not None and self.years_of_experience > 80:
            from django.core.exceptions import ValidationError
            raise ValidationError({"years_of_experience": _("Experience cannot exceed 80 years.")})
