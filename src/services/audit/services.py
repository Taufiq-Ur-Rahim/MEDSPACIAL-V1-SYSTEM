
import re

from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import ValidationError

from .models import AuditEvent


SENSITIVE_KEYS = {
    "password",
    "password1",
    "password2",
    "old_password",
    "new_password",
    "token",
    "access_token",
    "refresh_token",
    "secret",
    "api_key",
    "authorization",
    "cookie",
    "session_key",
    "private_key",
}


def sanitize_data(value):
    """
    Recursively remove sensitive fields from audit metadata.

    Only JSON-compatible dictionaries, lists and primitive values
    should be supplied to this function.
    """
    if isinstance(value, dict):
        sanitized = {}

        for key, item in value.items():
            normalized = re.sub(
                r"[^a-z0-9]",
                "",
                str(key).lower(),
            )

            if normalized in {
                re.sub(r"[^a-z0-9]", "", key)
                for key in SENSITIVE_KEYS
            }:
                sanitized[str(key)] = "[REDACTED]"
            else:
                sanitized[str(key)] = sanitize_data(item)

        return sanitized

    if isinstance(value, (list, tuple)):
        return [sanitize_data(item) for item in value]

    if value is None or isinstance(value, (str, int, float, bool)):
        return value

    raise ValidationError(
        "Audit metadata must contain JSON-compatible values."
    )


def get_client_ip(request):
    if request is None:
        return None

    # Do not trust X-Forwarded-For unless the deployment's proxy
    # configuration explicitly sanitizes and controls this header.
    return request.META.get("REMOTE_ADDR")


def record_event(
    *,
    event_type,
    action,
    description,
    actor=None,
    organization=None,
    target=None,
    severity=AuditEvent.Severity.INFO,
    metadata=None,
    changes=None,
    request=None,
    request_id="",
):
    """
    Centralized audit event creation.

    Call this service from business operations after their successful
    database transaction or as part of the same transaction.
    """

    if not event_type or not event_type.strip():
        raise ValidationError("Event type is required.")

    if not description or not description.strip():
        raise ValidationError("Event description is required.")

    if actor is not None and not getattr(actor, "is_authenticated", False):
        actor = None

    content_type = None
    object_id = ""

    if target is not None:
        content_type = ContentType.objects.get_for_model(
            target,
            for_concrete_model=False,
        )
        object_id = str(target.pk)

    user_agent = ""

    if request is not None:
        user_agent = request.META.get("HTTP_USER_AGENT", "")[:500]

    return AuditEvent.objects.create(
        organization=organization,
        actor=actor,
        action=action,
        severity=severity,
        event_type=event_type.strip(),
        description=description.strip(),
        content_type=content_type,
        object_id=object_id,
        metadata=sanitize_data(metadata or {}),
        changes=sanitize_data(changes or {}),
        ip_address=get_client_ip(request),
        user_agent=user_agent,
        request_id=str(request_id or "")[:100],
    )
