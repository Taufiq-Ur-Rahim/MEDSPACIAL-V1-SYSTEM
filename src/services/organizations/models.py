
from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils.translation import gettext_lazy as _

from cities_light.models import Country, Region, City
from django_resized import ResizedImageField
from phonenumber_field.modelfields import PhoneNumberField
from smart_selects.db_fields import ChainedForeignKey
from tinymce.models import HTMLField

from src.core.bll import get_action_urls


class Organization(models.Model):
    """
    Represents an independent healthcare organization.

    A user can own multiple organizations.
    Organization-specific access is managed through OrganizationMembership.
    """

    class VerificationStatus(models.TextChoices):
        PENDING = "pending", _("Pending")
        APPROVED = "approved", _("Approved")
        REJECTED = "rejected", _("Rejected")

    allowed_actions = ["list", "create", "detail", "update", "delete"]

    use_modal = {
        "create": False,
        "update": False,
    }

    # Organization identity
    thumbnail_image = ResizedImageField(
        upload_to="organizations/img/logo/",
        null=True,
        blank=True,
        size=[250, 250],
        quality=75,
        force_format="PNG",
        crop=["middle", "center"],
        help_text=_("Organization logo. Recommended dimensions: 250x250 pixels."),
    )

    name = models.CharField(
        max_length=255,
        verbose_name=_("Organization Name"),
    )

    tagline = models.CharField(
        max_length=255,
        blank=True,
        null=True,
    )

    accreditation = models.CharField(
        max_length=255,
        blank=True,
        null=True,
    )

    established_year = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        verbose_name=_("Established Year"),
    )

    description = models.TextField(
        verbose_name=_("Short Description"),
        blank=True,
        null=True,
    )

    content = HTMLField(
        verbose_name=_("Detailed Description"),
        blank=True,
        null=True,
    )

    # Contact information
    phone = PhoneNumberField(
        region="US",
        null=True,
        blank=True,
    )

    email = models.EmailField(
        max_length=255,
        null=True,
        blank=True,
    )

    address = models.CharField(
        max_length=255,
        null=True,
        blank=True,
    )

    country = models.ForeignKey(
        Country,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="organizations",
    )

    state = ChainedForeignKey(
        Region,
        chained_field="country",
        chained_model_field="country",
        show_all=False,
        auto_choose=True,
        sort=True,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="organizations",
    )

    city = ChainedForeignKey(
        City,
        chained_field="state",
        chained_model_field="region",
        show_all=False,
        auto_choose=True,
        sort=True,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="organizations",
    )

    # Legal and verification information
    license_number = models.CharField(
        max_length=200,
        blank=True,
        null=True,
    )

    license_expiry_date = models.DateField(
        blank=True,
        null=True,
    )

    license_document = models.FileField(
        upload_to="organizations/licenses/",
        blank=True,
        null=True,
    )

    other_documents = models.FileField(
        upload_to="organizations/documents/",
        blank=True,
        null=True,
    )

    verification_status = models.CharField(
        max_length=20,
        choices=VerificationStatus.choices,
        default=VerificationStatus.PENDING,
        db_index=True,
    )

    verification_notes = models.TextField(
        blank=True,
        null=True,
    )

    # Primary organization administrator.
    # ForeignKey allows one user to own multiple organizations.
    # Keep the field name to preserve existing ownership data.
    owned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="organizations",
        verbose_name=_("Primary Administrator"),
        help_text=_("Primary administrator responsible for this organization."),
    )

    # Organization status
    is_active = models.BooleanField(
        default=True,
        db_index=True,
    )

    is_completed = models.BooleanField(
        default=False,
    )

    # Internal administration notes
    note = models.TextField(
        blank=True,
        null=True,
        help_text=_("Internal notes visible to platform administrators."),
    )

    # Timestamps
    created_on = models.DateTimeField(
        auto_now_add=True,
    )

    updated_on = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["-created_on"]
        verbose_name = _("Organization")
        verbose_name_plural = _("Organizations")

        indexes = [
            models.Index(
                fields=["is_active", "verification_status"],
                name="org_active_verify_idx",
            ),
        ]

    def __str__(self):
        return self.name or f"Organization #{self.pk}"

    @property
    def get_display_fields(self):
        return [
            "thumbnail_image",
            "name",
            "tagline",
            "email",
            "phone",
            "city",
            "state",
            "country",
            "owned_by",
            "verification_status",
            "is_active",
            "is_completed",
            "created_on",
        ]

    def get_action_urls(self, user):
        include_create = isinstance(self, type)
        return get_action_urls(self, user, include_create)


class OrganizationMember(models.Model):
    """
    Connects a global platform user to an organization.

    The same user may have different roles in different organizations.
    """

    class Role(models.TextChoices):
        PRIMARY_ADMIN = "primary_admin", _("Primary Administrator")
        ADMIN = "admin", _("Organization Administrator")
        MEMBER = "member", _("Organization Member")

    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="members",
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="organization_memberships",
    )

    role = models.CharField(
        max_length=30,
        choices=Role.choices,
        default=Role.MEMBER,
        db_index=True,
    )

    # Granular organization-level permissions.
    # Actual permission enforcement will be implemented in the
    # organization permission mixins.
    permissions = models.JSONField(
        default=dict,
        blank=True,
        help_text=_("Additional organization-specific permissions."),
    )

    is_active = models.BooleanField(
        default=True,
        db_index=True,
    )

    invited_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="organization_invitations_sent",
    )

    joined_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["-joined_at"]

        verbose_name = _("Organization Membership")
        verbose_name_plural = _("Organization Memberships")

        constraints = [
            models.UniqueConstraint(
                fields=["organization", "user"],
                name="unique_org_user_membership",
            ),

            # An organization cannot have two Primary Admin memberships.
            models.UniqueConstraint(
                fields=["organization", "role"],
                condition=Q(role="primary_admin"),
                name="unique_org_primary_admin",
            ),
        ]

        indexes = [
            models.Index(
                fields=["organization", "is_active"],
                name="org_member_active_idx",
            ),
            models.Index(
                fields=["user", "is_active"],
                name="user_member_active_idx",
            ),
        ]

    def __str__(self):
        return (
            f"{self.user} - {self.organization} "
            f"({self.get_role_display()})"
        )

    @property
    def get_display_fields(self):
        return [
            "user",
            "organization",
            "role",
            "is_active",
            "invited_by",
            "joined_at",
        ]

    def get_action_urls(self, user):
        include_create = isinstance(self, type)
        return get_action_urls(self, user, include_create)


# Backward-compatible naming for existing references.
# The actual Django model remains OrganizationMember so its
# existing database table and migration identity are preserved.
OrganizationMembership = OrganizationMember
