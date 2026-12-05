from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Q
from django.http import HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy

from .mixins import (
    GenericListViewMixin,
    GenericDetailViewMixin,
    GenericCreateViewMixin,
    GenericUpdateViewMixin,
    GenericDeleteViewMixin,
)
from src.services.organizations.filters import (
    OrganizationFilter,
    OrganizationMemberFilter,
)
from src.services.organizations.forms import (
    OrganizationForm,
    OrganizationMemberForm,
)
from src.services.organizations.models import Organization, OrganizationMember
from ..doctors.models import Doctor


class OrganizationAccessMixin:
    """
    Shared organization access rules.

    Platform administrators can access all organizations.
    Other users are restricted to organizations they own or
    actively belong to through OrganizationMember.
    """

    def check_permission(self, user):
        """
        Organization access is controlled through organization
        membership and role permissions rather than global Django
        model permissions.
        """
        return None

    def is_platform_admin(self):
        user = self.request.user
        return (
            user.is_authenticated
            and (
                user.is_superuser
                or getattr(user, "is_platform_admin", False)
            )
        )

    def get_accessible_organizations(self):
        user = self.request.user

        if self.is_platform_admin():
            return Organization.objects.all()

        return Organization.objects.filter(
            Q(owned_by=user)
            | Q(
                members__user=user,
                members__is_active=True,
            )
        ).distinct()

    def get_organization(self):
        organization = get_object_or_404(
            self.get_accessible_organizations(),
            pk=self.kwargs.get("organization_pk")
            or self.kwargs.get("pk"),
        )
        return organization

    def get_membership(self, organization=None):
        if self.is_platform_admin():
            return None

        organization = organization or self.get_organization()

        if organization.owned_by_id == self.request.user.pk:
            return None

        return OrganizationMember.objects.filter(
            organization=organization,
            user=self.request.user,
            is_active=True,
        ).first()

    def has_organization_permission(self, permission, organization=None):
        if self.is_platform_admin():
            return True

        organization = organization or self.get_organization()

        # The organization owner is always treated as its Primary Admin.
        if organization.owned_by_id == self.request.user.pk:
            return True

        membership = self.get_membership(organization)

        if not membership:
            return False

        if membership.role == OrganizationMember.Role.PRIMARY_ADMIN:
            return True

        if membership.role == OrganizationMember.Role.ADMIN:
            return bool((membership.permissions or {}).get(permission, False))

        return False

    def require_organization_permission(self, permission, organization=None):
        if not self.has_organization_permission(permission, organization):
            raise PermissionDenied(
                "You do not have permission to perform this action "
                "in this organization."
            )


# ============================================================
# ORGANIZATION VIEWS
# ============================================================

class OrganizationListView(
    OrganizationAccessMixin,
    GenericListViewMixin,
):
    model = Organization
    filter_class = OrganizationFilter
    template_name = "organizations/organization_list.html"
    paginate_by = 20
    permission_prefix = "organizations"

    def get_queryset(self):
        return self.get_accessible_organizations().select_related(
            "owned_by",
            "country",
            "state",
            "city",
        ).order_by("-created_on")


class OrganizationDetailView(
    OrganizationAccessMixin,
    GenericDetailViewMixin,
):
    model = Organization
    template_name = "organizations/organization_detail.html"
    permission_prefix = "organizations"

    def get_queryset(self):
        return self.get_accessible_organizations().select_related(
            "owned_by",
            "country",
            "state",
            "city",
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        organization = self.object

        context["members"] = organization.members.filter(
            is_active=True
        ).select_related("user")

        context["doctors"] = (
            organization.doctors.filter(
                status=Doctor.Status.ACTIVE
            )
            .select_related("user")
        )

        context["member_count"] = context["members"].count()

        context["is_primary_admin"] = (
            self.is_platform_admin()
            or organization.owned_by_id == self.request.user.pk
            or (
                self.get_membership(organization)
                and self.get_membership(organization).role
                == OrganizationMember.Role.PRIMARY_ADMIN
            )
        )

        context["can_manage_organization"] = (
            self.has_organization_permission(
                "manage_organization",
                organization,
            )
        )

        context["can_manage_members"] = (
            self.has_organization_permission(
                "manage_members",
                organization,
            )
        )

        return context


class OrganizationCreateView(
    OrganizationAccessMixin,
    GenericCreateViewMixin,
):
    model = Organization
    form_class = OrganizationForm
    template_name = "include/object_form.html"
    permission_prefix = "organizations"
    success_url = reverse_lazy("organizations:organization_list")

    @transaction.atomic
    def form_valid(self, form):
        organization = form.save(commit=False)

        # Never accept the primary administrator from POST data.
        organization.owned_by = self.request.user
        organization.save()
        form.save_m2m()

        # The creator automatically becomes the Primary Admin.
        OrganizationMember.objects.create(
            organization=organization,
            user=self.request.user,
            role=OrganizationMember.Role.PRIMARY_ADMIN,
            is_active=True,
        )

        messages.success(
            self.request,
            "Organization created successfully. "
            "You are now its Primary Admin.",
        )

        return redirect(self.get_success_url())


class OrganizationUpdateView(
    OrganizationAccessMixin,
    GenericUpdateViewMixin,
):
    model = Organization
    form_class = OrganizationForm
    template_name = "include/object_form.html"
    permission_prefix = "organizations"
    success_url = reverse_lazy("organizations:organization_list")

    def get_queryset(self):
        return self.get_accessible_organizations()

    def dispatch(self, request, *args, **kwargs):
        organization = get_object_or_404(
            self.get_queryset(),
            pk=kwargs.get("pk"),
        )

        self.require_organization_permission(
            "manage_organization",
            organization,
        )

        return super().dispatch(request, *args, **kwargs)


# ============================================================
# ORGANIZATION MEMBER VIEWS
# ============================================================

class OrganizationMemberListView(
    OrganizationAccessMixin,
    GenericListViewMixin,
):
    model = OrganizationMember
    filter_class = OrganizationMemberFilter
    template_name = "include/object_list.html"
    paginate_by = 20
    permission_prefix = "organizations"

    def get_queryset(self):
        organization = self.get_organization()

        return OrganizationMember.objects.filter(
            organization=organization
        ).select_related(
            "user",
            "organization",
            "invited_by",
        ).order_by("-joined_at")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        organization = self.get_organization()

        context["organization"] = organization
        context["can_manage_members"] = (
            self.has_organization_permission(
                "manage_members",
                organization,
            )
        )

        return context


class OrganizationMemberCreateView(
    OrganizationAccessMixin,
    GenericCreateViewMixin,
):
    model = OrganizationMember
    form_class = OrganizationMemberForm
    template_name = "include/object_form.html"
    permission_prefix = "organizations"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["organization"] = self.get_organization()
        return kwargs

    def dispatch(self, request, *args, **kwargs):
        organization = self.get_organization()

        self.require_organization_permission(
            "manage_members",
            organization,
        )

        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        organization = self.get_organization()

        member = form.save(commit=False)

        # These values must always come from the server.
        member.organization = organization
        member.invited_by = self.request.user

        if member.role == OrganizationMember.Role.PRIMARY_ADMIN:
            raise PermissionDenied(
                "The Primary Admin role cannot be assigned through "
                "member management."
            )
        if (
            member.role == OrganizationMember.Role.ADMIN
            and not self.is_platform_admin()
            and organization.owned_by_id != self.request.user.pk
        ):
            membership = self.get_membership(organization)

            if (
                not membership
                or membership.role != OrganizationMember.Role.PRIMARY_ADMIN
            ):
                raise PermissionDenied(
                    "Only the Primary Admin can assign the Admin role."
                )

        member.save()
        form.save_m2m()

        messages.success(
            self.request,
            "Organization member added successfully.",
        )

        return redirect(
            "organizations:organization_member_list",
            organization_pk=organization.pk,
        )


class OrganizationMemberUpdateView(
    OrganizationAccessMixin,
    GenericUpdateViewMixin,
):
    model = OrganizationMember
    form_class = OrganizationMemberForm
    template_name = "include/object_form.html"
    permission_prefix = "organizations"

    def get_queryset(self):
        organization = self.get_organization()

        return OrganizationMember.objects.filter(
            organization=organization
        ).exclude(
            role=OrganizationMember.Role.PRIMARY_ADMIN
        )

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["organization"] = self.get_organization()
        return kwargs

    def dispatch(self, request, *args, **kwargs):
        organization = self.get_organization()

        self.require_organization_permission(
            "manage_members",
            organization,
        )

        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        organization = self.get_organization()

        member = form.save(commit=False)
        member.organization = organization

        if member.role == OrganizationMember.Role.PRIMARY_ADMIN:
            raise PermissionDenied(
                "The Primary Admin role cannot be assigned through "
                "member management."
            )
        if (
            member.role == OrganizationMember.Role.ADMIN
            and not self.is_platform_admin()
            and organization.owned_by_id != self.request.user.pk
        ):
            membership = self.get_membership(organization)

            if (
                not membership
                or membership.role != OrganizationMember.Role.PRIMARY_ADMIN
            ):
                raise PermissionDenied(
                    "Only the Primary Admin can assign the Admin role."
                )

        member.save()
        form.save_m2m()

        messages.success(
            self.request,
            "Organization member updated successfully.",
        )

        return redirect(
            "organizations:organization_member_list",
            organization_pk=organization.pk,
        )


class OrganizationMemberDeleteView(
    OrganizationAccessMixin,
    GenericDeleteViewMixin,
):
    model = OrganizationMember
    permission_prefix = "organizations"

    def get_queryset(self):
        organization = self.get_organization()

        return OrganizationMember.objects.filter(
            organization=organization
        ).exclude(
            role=OrganizationMember.Role.PRIMARY_ADMIN
        )

    def get_object(self):
        return get_object_or_404(
            self.get_queryset(),
            pk=self.kwargs["pk"],
        )

    def dispatch(self, request, *args, **kwargs):
        organization = self.get_organization()

        self.require_organization_permission(
            "manage_members",
            organization,
        )

        return super().dispatch(request, *args, **kwargs)

    def get(self, request, *args, **kwargs):
        return HttpResponseNotAllowed(["POST"])

    def post(self, request, *args, **kwargs):
        organization = self.get_organization()
        member = self.get_object()

        # Only the Primary Admin or platform administrator can
        # remove another Admin.
        if (
            member.role == OrganizationMember.Role.ADMIN
            and not self.is_platform_admin()
            and organization.owned_by_id != request.user.pk
        ):
            membership = self.get_membership(organization)

            if (
                not membership
                or membership.role != OrganizationMember.Role.PRIMARY_ADMIN
            ):
                raise PermissionDenied(
                    "Only the Primary Admin can remove another Admin."
                )

        member.delete()

        messages.success(
            request,
            "Organization member removed successfully.",
        )

        return redirect(
            "organizations:organization_member_list",
            organization_pk=organization.pk,
        )