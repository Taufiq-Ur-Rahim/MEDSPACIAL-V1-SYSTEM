
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied

from src.services.organizations.models import Organization, OrganizationMember


class PatientAccessMixin(LoginRequiredMixin):
    """
    Provides organization-scoped access to patient records.

    Users can only access patients belonging to organizations
    they are authorized to access.
    """

    permission_key = "manage_patients"

    def accessible_organizations(self):
        user = self.request.user

        if user.is_superuser:
            return Organization.objects.all()

        owned_organizations = Organization.objects.filter(
            owned_by=user
        )

        member_organizations = Organization.objects.filter(
            members__user=user
        )

        return (owned_organizations | member_organizations).distinct()

    def can_manage_patients(self, organization):
        user = self.request.user

        if user.is_superuser or user.is_staff:
            return True

        if organization.owned_by_id == user.pk:
            return True

        membership = OrganizationMember.objects.filter(
            organization=organization,
            user=user,
            is_active=True,
        ).first()

        if not membership:
            return False

        if membership.role == OrganizationMember.Role.PRIMARY_ADMIN:
            return True

        if membership.role == OrganizationMember.Role.ADMIN:
            permissions = getattr(membership, "permissions", {}) or {}
            return bool(permissions.get(self.permission_key, False))

        return False

    def require_patient_management(self, organization):
        if not self.can_manage_patients(organization):
            raise PermissionDenied(
                "You do not have permission to manage patients "
                "in this organization."
            )

    def get_accessible_patient_queryset(self):
        from .models import Patient

        return Patient.objects.filter(
            organization__in=self.accessible_organizations()
        ).select_related(
            "organization",
            "created_by",
        )

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["actor"] = self.request.user
        kwargs["accessible_organizations"] = self.accessible_organizations()
        return kwargs
