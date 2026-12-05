from django.db.models import Q
from src.services.organizations.models import Organization
from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import PasswordChangeView
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import UpdateView

from src.services.accounts.forms import UserProfileForm
from src.services.users.models import User


class HomeView(View):
    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect("accounts:cross-auth")

        return redirect("account_login")


class CrossAuthView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        user = request.user

        # Platform administrators enter the platform administration area.
        if user.is_platform_admin:
            return redirect("users:user_list")

        # Existing organization owners and active members enter
        # their organization workspace.
        has_organization = Organization.objects.filter(
            Q(owned_by=user)
            | Q(
                members__user=user,
                members__is_active=True,
            )
        ).distinct().exists()

        if has_organization:
            return redirect("organizations:organization_list")

        # A newly registered user must create an organization first.
        return redirect("organizations:organization_create")


class LogoutView(LoginRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        logout(request)
        return redirect("account_login")


class UserUpdateView(LoginRequiredMixin, UpdateView):
    model = User
    template_name = "accounts/account_update.html"
    context_object_name = "form"
    form_class = UserProfileForm

    def get_object(self, queryset=None):
        return self.request.user

    def form_valid(self, form):
        messages.success(
            self.request,
            "Profile updated successfully.",
        )
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy("accounts:account_update")


class UserPasswordChangeView(
    LoginRequiredMixin,
    PasswordChangeView,
):
    template_name = "accounts/password_change_form.html"
    success_url = reverse_lazy("accounts:password_change")

    def form_valid(self, form):
        messages.success(
            self.request,
            "Your password has been changed successfully.",
        )
        return super().form_valid(form)