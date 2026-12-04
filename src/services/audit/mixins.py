
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.db.models import Q

from src.services.organizations.models import (
    Organization,
    OrganizationMember,
)

from src.core.mixins import (
    CustomListViewMixin,
    CustomDetailViewMixin,
    CustomCreateViewMixin,
    CustomUpdateViewMixin,
    CustomDeleteViewMixin,
)

class GenericListViewMixin(CustomListViewMixin):
    permission_prefix = "audit"

class GenericDetailViewMixin(CustomDetailViewMixin):
    permission_prefix = "audit"

class GenericCreateViewMixin(CustomCreateViewMixin):
    permission_prefix = "audit"

class GenericUpdateViewMixin(CustomUpdateViewMixin):
    permission_prefix = "audit"

class GenericDeleteViewMixin(CustomDeleteViewMixin):
    permission_prefix = "audit"

class AuditOrganizationAccessMixin(LoginRequiredMixin):
    """Organization-level audit history access control."""

    def is_platform_admin(self):
        user = self.request.user

        return bool(
            user.is_authenticated
            and (
                user.is_superuser
                or getattr(user, "is_platform_admin", False)
            )
        )

    def accessible_organizations(self):
        user = self.request.user

        if self.is_platform_admin():
            return Organization.objects.filter(is_active=True)

        return Organization.objects.filter(
            Q(owned_by=user)
            | Q(members__user=user, members__is_active=True),
            is_active=True,
        ).distinct()

    def membership_for(self, organization):
        return OrganizationMember.objects.filter(
            organization=organization,
            user=self.request.user,
            is_active=True,
        ).first()

    def can_view_audit(self, organization):
        user = self.request.user

        if not user.is_authenticated or not organization.is_active:
            return False

        if (
            self.is_platform_admin()
            or organization.owned_by_id == user.pk
        ):
            return True

        membership = self.membership_for(organization)

        if membership is None:
            return False

        if membership.role == OrganizationMember.Role.PRIMARY_ADMIN:
            return True

        permissions = membership.permissions or {}

        return bool(
            permissions.get("view_audit_logs", False)
            or permissions.get("manage_audit_logs", False)
        )

    def viewable_organizations(self):
        organizations = self.accessible_organizations()

        if self.is_platform_admin():
            return organizations

        allowed_ids = [
            organization.pk
            for organization in organizations
            if self.can_view_audit(organization)
        ]

        return organizations.filter(pk__in=allowed_ids)

    def get_accessible_events(self):
        from .selectors import audit_events_for_organizations

        return audit_events_for_organizations(
            self.viewable_organizations()
        )

    def get_audit_event(self, pk):
        from django.shortcuts import get_object_or_404

        return get_object_or_404(
            self.get_accessible_events(),
            pk=pk,
        )

    def require_audit_access(self, organization):
        if not self.can_view_audit(organization):
            raise PermissionDenied(
                "You do not have permission to view audit history "
                "for this organization."
            )
