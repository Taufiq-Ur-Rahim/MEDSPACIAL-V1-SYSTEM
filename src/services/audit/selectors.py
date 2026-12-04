
from django.db.models import Q

from .models import AuditEvent


def audit_events_for_organizations(organizations):
    """Return events restricted to the supplied organizations."""

    return (
        AuditEvent.objects.filter(
            organization__in=organizations,
        )
        .select_related(
            "organization",
            "actor",
            "content_type",
        )
        .order_by("-created_at", "-id")
    )


def audit_event_detail_queryset(organizations):
    return audit_events_for_organizations(organizations)


def search_audit_events(queryset, search):
    search = (search or "").strip()

    if not search:
        return queryset

    return queryset.filter(
        Q(event_type__icontains=search)
        | Q(description__icontains=search)
        | Q(object_id__icontains=search)
        | Q(actor__username__icontains=search)
        | Q(actor__email__icontains=search)
        | Q(request_id__icontains=search)
    )
