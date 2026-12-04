from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils.translation import gettext_lazy as _

from src.core.bll import get_action_urls
from src.services.organizations.models import Organization


class Doctor(models.Model):
    """A professional doctor profile belonging to one healthcare organization."""

    class Status(models.TextChoices):
        ACTIVE = "active", _("Active")
        INACTIVE = "inactive", _("Inactive")
        SUSPENDED = "suspended", _("Suspended")

    allowed_actions = ["list", "create", "detail", "update", "delete"]
    use_modal = {"create": False, "update": False}

    organization = models.ForeignKey(
        Organization,
        on_delete=models.PROTECT,
        related_name="doctors",
    )
    # A doctor may be registered before being given a platform login.
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="doctor_profiles",
    )

    first_name = models.CharField(max_length=120)
    last_name = models.CharField(max_length=120, blank=True)
    email = models.EmailField(blank=True)
    phone_number = models.CharField(max_length=30, blank=True)

    registration_number = models.CharField(
        max_length=100,
        blank=True,
        help_text=_("Medical council / professional registration number."),
    )
    registration_issuing_authority = models.CharField(max_length=180, blank=True)
    registration_expiry_date = models.DateField(null=True, blank=True)

    specialization = models.CharField(max_length=180, blank=True, db_index=True)
    qualification = models.TextField(blank=True)
    department = models.CharField(max_length=150, blank=True, db_index=True)
    designation = models.CharField(max_length=150, blank=True)
    years_of_experience = models.PositiveSmallIntegerField(default=0)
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
        related_name="doctor_profiles_created",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["first_name", "last_name"]
        verbose_name = _("Doctor")
        verbose_name_plural = _("Doctors")
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "user"],
                condition=Q(user__isnull=False),
                name="uniq_doctor_user_per_org",
            ),
            models.UniqueConstraint(
                fields=["organization", "registration_number"],
                condition=~Q(registration_number=""),
                name="uniq_doctor_reg_per_org",
            ),
        ]
        indexes = [
            models.Index(fields=["organization", "status"]),
            models.Index(fields=["organization", "specialization"]),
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
            "full_name", "registration_number", "specialization",
            "qualification", "department", "phone_number", "email",
            "years_of_experience", "status", "created_at",
        ]

    def get_action_urls(self, user):
        return get_action_urls(self, user, isinstance(self, type))

    def clean(self):
        super().clean()
        self.first_name = (self.first_name or "").strip()
        self.last_name = (self.last_name or "").strip()
        self.registration_number = (self.registration_number or "").strip().upper()
        self.email = (self.email or "").strip().lower()
        if self.years_of_experience is not None and self.years_of_experience > 80:
            from django.core.exceptions import ValidationError
            raise ValidationError({"years_of_experience": _("Experience cannot exceed 80 years.")})
