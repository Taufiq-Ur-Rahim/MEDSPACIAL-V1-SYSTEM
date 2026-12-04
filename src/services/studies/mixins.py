
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.db.models import Q

from src.core.mixins import (
    CustomListViewMixin,
    CustomDetailViewMixin,
    CustomCreateViewMixin,
    CustomUpdateViewMixin,
    CustomDeleteViewMixin,
)
from src.services.organizations.models import Organization, OrganizationMember


class GenericListViewMixin(CustomListViewMixin):
    permission_prefix = "studies"


class GenericDetailViewMixin(CustomDetailViewMixin):
    permission_prefix = "studies"


class GenericCreateViewMixin(CustomCreateViewMixin):
    permission_prefix = "studies"


class GenericUpdateViewMixin(CustomUpdateViewMixin):
    permission_prefix = "studies"


class GenericDeleteViewMixin(CustomDeleteViewMixin):
    permission_prefix = "studies"


class StudyOrganizationAccessMixin(LoginRequiredMixin):
    permission_key = "manage_studies"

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

    def can_manage_studies(self, organization):
        user = self.request.user

        if not user.is_authenticated or not organization.is_active:
            return False

        if self.is_platform_admin() or organization.owned_by_id == user.pk:
            return True

        membership = OrganizationMember.objects.filter(
            organization=organization,
            user=user,
            is_active=True,
        ).first()

        if membership is None:
            return False

        if membership.role == OrganizationMember.Role.PRIMARY_ADMIN:
            return True

        if membership.role == OrganizationMember.Role.ADMIN:
            return bool(
                (membership.permissions or {}).get(self.permission_key, False)
            )

        return False

    def require_study_management(self, organization):
        if not self.can_manage_studies(organization):
            raise PermissionDenied(
                "You do not have permission to manage studies in this organization."
            )

    def check_permission(self, user):
        # The Core permission mixin normally bypasses superusers only.
        # Platform administrators must also have platform-wide access.
        if self.is_platform_admin():
            return
        return super().check_permission(user)

    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .filter(
                organization__in=self.accessible_organizations(),
                organization__is_active=True,
            )
            .select_related(
                "organization",
                "patient",
                "referring_doctor",
                "assigned_technician",
                "created_by",
                "updated_by",
            )
        )

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["actor"] = self.request.user
        kwargs["accessible_organizations"] = self.accessible_organizations()
        return kwargs
