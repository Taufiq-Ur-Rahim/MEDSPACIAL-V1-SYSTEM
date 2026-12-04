
import uuid

from django.conf import settings
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import ValidationError
from django.db import models
from django.utils.translation import gettext_lazy as _

from src.services.organizations.models import Organization


class ImmutableAuditQuerySet(models.QuerySet):
    """Prevent ordinary queryset modifications to historical audit records."""

    def update(self, **kwargs):
        raise ValidationError("Audit events cannot be modified.")

    def delete(self):
        raise ValidationError("Audit events cannot be deleted.")

    def bulk_update(self, objs, fields, batch_size=None):
        raise ValidationError("Audit events cannot be modified.")


class AuditEvent(models.Model):
    """Immutable record of a security or business operation."""

    class Action(models.TextChoices):
        CREATE = "create", _("Create")
        UPDATE = "update", _("Update")
        DELETE = "delete", _("Delete")
        VIEW = "view", _("View")
        LOGIN = "login", _("Login")
        LOGOUT = "logout", _("Logout")
        ACCESS = "access", _("Access")
        APPROVE = "approve", _("Approve")
        REJECT = "reject", _("Reject")
        FINALIZE = "finalize", _("Finalize")
        CANCEL = "cancel", _("Cancel")
        EXPORT = "export", _("Export")
        UPLOAD = "upload", _("Upload")
        DOWNLOAD = "download", _("Download")
        OTHER = "other", _("Other")

    class Severity(models.TextChoices):
        INFO = "info", _("Information")
        WARNING = "warning", _("Warning")
        CRITICAL = "critical", _("Critical")

    # Stable event identifier
    event_id = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
    )

    # Tenant context. Null is allowed for platform-level events.
    organization = models.ForeignKey(
        Organization,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="audit_events",
    )

    # Actor may become unavailable if the user account is removed.
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_events",
    )

    action = models.CharField(
        max_length=20,
        choices=Action.choices,
        db_index=True,
    )

    severity = models.CharField(
        max_length=20,
        choices=Severity.choices,
        default=Severity.INFO,
        db_index=True,
    )

    event_type = models.CharField(
        max_length=100,
        db_index=True,
        help_text=_("Examples: patients.patient.created, reports.report.finalized"),
    )

    description = models.CharField(max_length=500)

    # Generic target reference without cascading into clinical records.
    content_type = models.ForeignKey(
        ContentType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_events",
    )

    object_id = models.CharField(
        max_length=100,
        blank=True,
        default="",
        db_index=True,
    )

    # Sanitized structured event information.
    metadata = models.JSONField(default=dict, blank=True)
    changes = models.JSONField(default=dict, blank=True)

    # Request context
    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
    )

    user_agent = models.CharField(
        max_length=500,
        blank=True,
    )

    request_id = models.CharField(
        max_length=100,
        blank=True,
        db_index=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
    )

    objects = ImmutableAuditQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = _("Audit Event")
        verbose_name_plural = _("Audit Events")

        indexes = [
            models.Index(
                fields=["organization", "created_at"],
                name="audit_org_created_idx",
            ),
            models.Index(
                fields=["organization", "action", "created_at"],
                name="audit_org_action_idx",
            ),
            models.Index(
                fields=["organization", "event_type"],
                name="audit_org_type_idx",
            ),
            models.Index(
                fields=["actor", "created_at"],
                name="audit_actor_date_idx",
            ),
            models.Index(
                fields=["severity", "created_at"],
                name="audit_severity_date_idx",
            ),
        ]

    def __str__(self):
        return f"{self.event_type} - {self.created_at}"

    def save(self, *args, **kwargs):
        if self.pk and type(self).objects.filter(pk=self.pk).exists():
            raise ValidationError(
                "Audit events are immutable and cannot be updated."
            )

        if not self.event_type.strip():
            raise ValidationError("Event type is required.")

        if not self.description.strip():
            raise ValidationError("Event description is required.")

        if not isinstance(self.metadata, dict):
            raise ValidationError("Metadata must be a JSON object.")

        if not isinstance(self.changes, dict):
            raise ValidationError("Changes must be a JSON object.")

        self.full_clean()
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError(
            "Audit events are immutable and cannot be deleted."
        )

    def clean(self):
        super().clean()

        if self.organization_id and self.actor_id:
            membership = (
                self.organization.members
                .filter(user_id=self.actor_id, is_active=True)
                .exists()
            )

            is_owner = (
                self.organization.owned_by_id == self.actor_id
            )

            if not membership and not is_owner:
                raise ValidationError({
                    "actor": _(
                        "The actor must belong to the specified organization."
                    )
                })
