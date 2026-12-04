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

from .models import ImagingSeries


class GenericListViewMixin(CustomListViewMixin):
    permission_prefix = "imaging"

class GenericDetailViewMixin(CustomDetailViewMixin):
    permission_prefix = "imaging"

class GenericCreateViewMixin(CustomCreateViewMixin):
    permission_prefix = "imaging"

class GenericUpdateViewMixin(CustomUpdateViewMixin):
    permission_prefix = "imaging"

class GenericDeleteViewMixin(CustomDeleteViewMixin):
    permission_prefix = "imaging"

class ImagingOrganizationAccessMixin(LoginRequiredMixin):

    permission_key = "manage_imaging"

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

    def can_manage_imaging(self, organization):
        user = self.request.user

        if not user.is_authenticated or not organization.is_active:
            return False

        if self.is_platform_admin():
            return True

        if organization.owned_by_id == user.pk:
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
            permissions = membership.permissions or {}

            return bool(
                permissions.get(self.permission_key, False)
                or permissions.get("manage_studies", False)
            )

        return False

    def require_imaging_management(self, organization):
        if not self.can_manage_imaging(organization):
            raise PermissionDenied(
                "You do not have permission to upload or manage imaging "
                "data for this organization."
            )

    def get_accessible_series(self):
        return (
            ImagingSeries.objects.filter(
                organization__in=self.accessible_organizations(),
                organization__is_active=True,
            )
            .select_related(
                "organization",
                "study",
                "study__patient",
                "uploaded_by",
            )
        )

    def get_series_object(self, pk):
        from django.shortcuts import get_object_or_404

        return get_object_or_404(
            self.get_accessible_series(),
            pk=pk,
        )