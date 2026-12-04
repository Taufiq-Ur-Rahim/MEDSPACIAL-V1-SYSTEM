from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from src.core.bll import get_action_urls
from src.services.organizations.models import Organization


class Patient(models.Model):
    """
    Represents a patient registered within a healthcare organization.

    A patient can have multiple imaging studies over time.
    Imaging-specific data must remain in the Studies and Imaging modules.
    """

    class Gender(models.TextChoices):
        MALE = "male", _("Male")
        FEMALE = "female", _("Female")
        OTHER = "other", _("Other")
        UNDISCLOSED = "undisclosed", _("Prefer not to say")

    class BloodGroup(models.TextChoices):
        A_POSITIVE = "A+", _("A+")
        A_NEGATIVE = "A-", _("A-")
        B_POSITIVE = "B+", _("B+")
        B_NEGATIVE = "B-", _("B-")
        AB_POSITIVE = "AB+", _("AB+")
        AB_NEGATIVE = "AB-", _("AB-")
        O_POSITIVE = "O+", _("O+")
        O_NEGATIVE = "O-", _("O-")
        UNKNOWN = "unknown", _("Unknown")

    class Status(models.TextChoices):
        ACTIVE = "active", _("Active")
        INACTIVE = "inactive", _("Inactive")
        ARCHIVED = "archived", _("Archived")

    allowed_actions = ["list", "create", "detail", "update", "delete"]

    use_modal = {
        "create": False,
        "update": False,
    }

    # ---------------------------------------------------------
    # ORGANIZATION
    # ---------------------------------------------------------

    organization = models.ForeignKey(
        Organization,
        on_delete=models.PROTECT,
        related_name="patients",
        verbose_name=_("Healthcare Organization"),
    )

    # ---------------------------------------------------------
    # PATIENT IDENTIFICATION
    # ---------------------------------------------------------

    patient_number = models.CharField(
        max_length=50,
        verbose_name=_("Patient Registration Number"),
        help_text=_(
            "Unique patient registration number within the organization."
        ),
    )

    first_name = models.CharField(
        max_length=120,
        verbose_name=_("First Name"),
    )

    middle_name = models.CharField(
        max_length=120,
        blank=True,
        verbose_name=_("Middle Name"),
    )

    last_name = models.CharField(
        max_length=120,
        blank=True,
        verbose_name=_("Last Name"),
    )

    date_of_birth = models.DateField(
        null=True,
        blank=True,
        verbose_name=_("Date of Birth"),
    )

    gender = models.CharField(
        max_length=20,
        choices=Gender.choices,
        default=Gender.UNDISCLOSED,
        db_index=True,
        verbose_name=_("Gender"),
    )

    blood_group = models.CharField(
        max_length=10,
        choices=BloodGroup.choices,
        default=BloodGroup.UNKNOWN,
        blank=True,
        verbose_name=_("Blood Group"),
    )

    # ---------------------------------------------------------
    # CONTACT INFORMATION
    # ---------------------------------------------------------

    email = models.EmailField(
        blank=True,
        verbose_name=_("Email Address"),
    )

    phone_number = models.CharField(
        max_length=30,
        blank=True,
        verbose_name=_("Phone Number"),
    )

    alternate_phone_number = models.CharField(
        max_length=30,
        blank=True,
        verbose_name=_("Alternate Phone Number"),
    )

    # ---------------------------------------------------------
    # ADDRESS INFORMATION
    # ---------------------------------------------------------

    address = models.TextField(
        blank=True,
        verbose_name=_("Residential Address"),
    )

    city = models.CharField(
        max_length=120,
        blank=True,
        verbose_name=_("City"),
    )

    state = models.CharField(
        max_length=120,
        blank=True,
        verbose_name=_("State / Province"),
    )

    postal_code = models.CharField(
        max_length=30,
        blank=True,
        verbose_name=_("Postal Code"),
    )

    country = models.CharField(
        max_length=120,
        blank=True,
        verbose_name=_("Country"),
    )

    # ---------------------------------------------------------
    # EMERGENCY CONTACT
    # ---------------------------------------------------------

    emergency_contact_name = models.CharField(
        max_length=180,
        blank=True,
        verbose_name=_("Emergency Contact Name"),
    )

    emergency_contact_relationship = models.CharField(
        max_length=100,
        blank=True,
        verbose_name=_("Relationship"),
    )

    emergency_contact_phone = models.CharField(
        max_length=30,
        blank=True,
        verbose_name=_("Emergency Contact Phone"),
    )

    # ---------------------------------------------------------
    # MEDICAL BACKGROUND
    # ---------------------------------------------------------

    known_allergies = models.TextField(
        blank=True,
        verbose_name=_("Known Allergies"),
        help_text=_("Record known allergies reported by the patient."),
    )

    medical_notes = models.TextField(
        blank=True,
        verbose_name=_("Medical Notes"),
        help_text=_("General clinical notes relevant to patient care."),
    )

    # ---------------------------------------------------------
    # RECORD MANAGEMENT
    # ---------------------------------------------------------

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
        db_index=True,
        verbose_name=_("Patient Status"),
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="patients_created",
        verbose_name=_("Created By"),
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("Created At"),
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_("Last Updated"),
    )

    # ---------------------------------------------------------
    # MODEL CONFIGURATION
    # ---------------------------------------------------------

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("Patient")
        verbose_name_plural = _("Patients")

        constraints = [
            models.UniqueConstraint(
                fields=["organization", "patient_number"],
                name="uniq_patient_number_per_org",
            ),
        ]

        indexes = [
            models.Index(
                fields=["organization", "status"],
                name="patient_org_status_idx",
            ),
            models.Index(
                fields=["organization", "first_name", "last_name"],
                name="patient_org_name_idx",
            ),
            models.Index(
                fields=["organization", "phone_number"],
                name="patient_org_phone_idx",
            ),
            models.Index(
                fields=["organization", "created_at"],
                name="patient_org_created_idx",
            ),
        ]

    # ---------------------------------------------------------
    # STRING REPRESENTATION
    # ---------------------------------------------------------

    def __str__(self):
        return f"{self.full_name} ({self.patient_number})"

    # ---------------------------------------------------------
    # PROPERTIES
    # ---------------------------------------------------------

    @property
    def full_name(self):
        return " ".join(
            part for part in [
                self.first_name,
                self.middle_name,
                self.last_name,
            ]
            if part
        ).strip()

    @property
    def age(self):
        if not self.date_of_birth:
            return None

        today = timezone.localdate()

        if self.date_of_birth > today:
            return None

        return (
                today.year
                - self.date_of_birth.year
                - (
                        (today.month, today.day)
                        < (self.date_of_birth.month, self.date_of_birth.day)
                )
        )

    @property
    def is_active(self):
        return self.status == self.Status.ACTIVE

    @property
    def get_display_fields(self):
        return [
            "patient_number",
            "full_name",
            "date_of_birth",
            "age",
            "gender",
            "phone_number",
            "email",
            "blood_group",
            "status",
            "created_at",
        ]

    # ---------------------------------------------------------
    # ACTION URL GENERATION
    # ---------------------------------------------------------

    def get_action_urls(self, user):
        return get_action_urls(self, user, isinstance(self, type))

    # ---------------------------------------------------------
    # MODEL VALIDATION
    # ---------------------------------------------------------

    def clean(self):
        super().clean()

        self.patient_number = (
                self.patient_number or ""
        ).strip().upper()

        self.first_name = (
                self.first_name or ""
        ).strip()

        self.middle_name = (
                self.middle_name or ""
        ).strip()

        self.last_name = (
                self.last_name or ""
        ).strip()

        self.email = (
                self.email or ""
        ).strip().lower()

        self.phone_number = (
                self.phone_number or ""
        ).strip()

        self.alternate_phone_number = (
                self.alternate_phone_number or ""
        ).strip()

        if not self.first_name:
            raise ValidationError({
                "first_name": _("First name is required.")
            })

        if not self.patient_number:
            raise ValidationError({
                "patient_number": _("Patient registration number is required.")
            })

        if self.date_of_birth and self.date_of_birth > timezone.localdate():
            raise ValidationError({
                "date_of_birth": _("Date of birth cannot be in the future.")
            })

    # ---------------------------------------------------------
    # SAFE DEACTIVATION
    # ---------------------------------------------------------

    def deactivate(self):
        """
        Deactivate a patient without physically deleting the record.

        Existing imaging studies and clinical attribution remain intact.
        """

        self.status = self.Status.INACTIVE

        self.save(
            update_fields=["status", "updated_at"]
        )
