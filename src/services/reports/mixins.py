from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.shortcuts import get_object_or_404

from src.services.organizations.models import Organization, OrganizationMember
from src.services.studies.models import Study

from .models import Report

from src.core.mixins import (
    CustomListViewMixin,
    CustomDetailViewMixin,
    CustomCreateViewMixin,
    CustomUpdateViewMixin,
    CustomDeleteViewMixin,
)

class GenericListViewMixin(CustomListViewMixin):
    permission_prefix = "reports"

class GenericDetailViewMixin(CustomDetailViewMixin):
    permission_prefix = "reports"

class GenericCreateViewMixin(CustomCreateViewMixin):
    permission_prefix = "reports"

class GenericUpdateViewMixin(CustomUpdateViewMixin):
    permission_prefix = "reports"

class GenericDeleteViewMixin(CustomDeleteViewMixin):
    permission_prefix = "reports"

class ReportOrganizationAccessMixin(LoginRequiredMixin):
    """Organization-scoped access rules for clinical reports."""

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

    def can_view_reports(self, organization):
        user = self.request.user

        if not user.is_authenticated or not organization.is_active:
            return False

        if self.is_platform_admin() or organization.owned_by_id == user.pk:
            return True

        membership = self.membership_for(organization)

        if membership is None:
            return False

        if membership.role == OrganizationMember.Role.PRIMARY_ADMIN:
            return True

        permissions = membership.permissions or {}
        return bool(
            permissions.get("view_reports", False)
            or permissions.get("manage_reports", False)
        )

    def can_manage_reports(self, organization):
        user = self.request.user

        if not user.is_authenticated or not organization.is_active:
            return False

        if self.is_platform_admin() or organization.owned_by_id == user.pk:
            return True

        membership = self.membership_for(organization)

        if membership is None:
            return False

        if membership.role == OrganizationMember.Role.PRIMARY_ADMIN:
            return True

        if membership.role == OrganizationMember.Role.ADMIN:
            return bool(
                (membership.permissions or {}).get("manage_reports", False)
            )

        return False

    def require_report_management(self, organization):
        if not self.can_manage_reports(organization):
            raise PermissionDenied(
                "You do not have permission to manage reports in this organization."
            )

    def viewable_organizations(self):
        organizations = self.accessible_organizations()

        if self.is_platform_admin():
            return organizations

        allowed_ids = []

        for organization in organizations:
            if self.can_view_reports(organization):
                allowed_ids.append(organization.pk)

        return organizations.filter(pk__in=allowed_ids)

    def manageable_organizations(self):
        organizations = self.accessible_organizations()

        if self.is_platform_admin():
            return organizations

        allowed_ids = []

        for organization in organizations:
            if self.can_manage_reports(organization):
                allowed_ids.append(organization.pk)

        return organizations.filter(pk__in=allowed_ids)

    def accessible_studies_for_creation(self):
        return (
            Study.objects.filter(
                organization__in=self.manageable_organizations(),
                organization__is_active=True,
            )
            .exclude(status=Study.Status.CANCELLED)
            .select_related("organization", "patient")
            .order_by("-study_date")
        )

    def get_accessible_reports(self):
        return (
            Report.objects.filter(
                organization__in=self.viewable_organizations(),
                organization__is_active=True,
            )
            .select_related(
                "organization",
                "study",
                "study__patient",
                "created_by",
                "finalized_by",
            )
            .prefetch_related("addenda")
        )

    def get_report_object(self, pk):
        return get_object_or_404(self.get_accessible_reports(), pk=pk)