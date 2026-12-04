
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

from src.services.organizations.models import (
    Organization,
    OrganizationMember,
)


# ============================================================
# GENERIC CRUD MIXINS
# ============================================================

class GenericListViewMixin(CustomListViewMixin):
    permission_prefix = "patients"


class GenericDetailViewMixin(CustomDetailViewMixin):
    permission_prefix = "patients"


class GenericCreateViewMixin(CustomCreateViewMixin):
    permission_prefix = "patients"


class GenericUpdateViewMixin(CustomUpdateViewMixin):
    permission_prefix = "patients"


class GenericDeleteViewMixin(CustomDeleteViewMixin):
    permission_prefix = "patients"


# ============================================================
# ORGANIZATION ACCESS CONTROL
# ============================================================

class PatientOrganizationAccessMixin(LoginRequiredMixin):
    """
    Organization-scoped access control for patient records.

    Platform administrators:
        Platform-wide access.

    Organization owners:
        Access to their own organizations.

    Primary administrators:
        Organization-wide patient management.

    Organization administrators:
        Access according to manage_patients permission.

    Organization members:
        No patient management by default.
    """

    permission_key = "manage_patients"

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

        owned = Organization.objects.filter(
            owned_by=user,
            is_active=True,
        )

        memberships = Organization.objects.filter(
            members__user=user,
            members__is_active=True,
            is_active=True,
        )

        return (owned | memberships).distinct()

    def get_membership(self, organization):
        return OrganizationMember.objects.filter(
            organization=organization,
            user=self.request.user,
            is_active=True,
        ).first()

    def can_manage_patients(self, organization):
        user = self.request.user

        if not user.is_authenticated or not organization.is_active:
            return False

        if self.is_platform_admin():
            return True

        if organization.owned_by_id == user.pk:
            return True

        membership = self.get_membership(organization)

        if membership is None:
            return False

        if membership.role == OrganizationMember.Role.PRIMARY_ADMIN:
            return True

        if membership.role == OrganizationMember.Role.ADMIN:
            return bool(
                (membership.permissions or {}).get(
                    self.permission_key,
                    False,
                )
            )

        return False

    def require_patient_management(self, organization):
        if not self.can_manage_patients(organization):
            raise PermissionDenied(
                "You do not have permission to manage patients "
                "in this organization."
            )

    def get_accessible_patient_queryset(self):
        from .models import Patient

        return (
            Patient.objects.filter(
                organization__in=self.accessible_organizations(),
                organization__is_active=True,
            )
            .select_related(
                "organization",
                "created_by",
            )
        )

    def get_queryset(self):
        queryset = super().get_queryset()

        return queryset.filter(
            organization__in=self.accessible_organizations(),
            organization__is_active=True,
        ).select_related(
            "organization",
            "created_by",
        )

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()

        kwargs["actor"] = self.request.user
        kwargs["accessible_organizations"] = (
            self.accessible_organizations()
        )

        return kwargs
