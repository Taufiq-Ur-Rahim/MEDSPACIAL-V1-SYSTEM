from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.urls import reverse_lazy

from src.services.organizations.models import Organization, OrganizationMember


class TechnicianOrganizationAccessMixin(LoginRequiredMixin):
    permission_key = "manage_technicians"

    def is_platform_admin(self):
        user = self.request.user
        return user.is_superuser or bool(getattr(user, "is_platform_admin", False))

    def accessible_organizations(self):
        user = self.request.user
        if self.is_platform_admin():
            return Organization.objects.all()
        return Organization.objects.filter(
            Q(owned_by=user) | Q(members__user=user, members__is_active=True)
        ).distinct()

    def can_manage(self, organization):
        if self.is_platform_admin() or organization.owned_by_id == self.request.user.pk:
            return True
        membership = OrganizationMember.objects.filter(
            organization=organization, user=self.request.user, is_active=True
        ).first()
        if not membership:
            return False
        if membership.role == OrganizationMember.Role.PRIMARY_ADMIN:
            return True
        if membership.role == OrganizationMember.Role.ADMIN:
            return bool((membership.permissions or {}).get(self.permission_key, False))
        return False

    def require_manage(self, organization):
        if not self.can_manage(organization):
            raise PermissionDenied("You do not have permission to manage technicians in this organization.")

    def get_queryset(self):
        return super().get_queryset().filter(
            organization__in=self.accessible_organizations()
        ).select_related("organization", "user", "created_by")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["actor"] = self.request.user
        return kwargs

    def get_success_url(self):
        messages.success(self.request, "Technician profile saved successfully.")
        return reverse_lazy("technicians:technician_list")
