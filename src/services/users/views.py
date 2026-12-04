from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import SetPasswordForm
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views import View

from src.services.users.filters import UserFilter
from src.services.users.forms import (
    UserRegistrationForm,
    UserUpdateForm,
)
from src.services.users.mixins import (
    GenericListViewMixin,
    GenericDetailViewMixin,
    GenericCreateViewMixin,
    GenericUpdateViewMixin,
    GenericDeleteViewMixin,
)

User = get_user_model()


class PlatformAdminRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Only platform administrators can manage platform accounts."""

    def test_func(self):
        return bool(
            getattr(self.request.user, "is_platform_admin", False)
        )

    def check_permission(self, user):
        # The platform-admin check above is the authorization boundary
        # for these Users module views.
        if not getattr(user, "is_platform_admin", False):
            raise PermissionDenied(
                "Platform administrator access is required."
            )


class UserListView(
    PlatformAdminRequiredMixin,
    GenericListViewMixin,
):
    model = User
    filter_class = UserFilter
    form_class = UserUpdateForm
    template_name = "include/object_list.html"
    paginated_items = 20


class UserCreateView(
    PlatformAdminRequiredMixin,
    GenericCreateViewMixin,
):
    model = User
    form_class = UserRegistrationForm
    template_name = "include/object_form.html"
    success_url = reverse_lazy("users:user_list")


class UserDetailView(
    PlatformAdminRequiredMixin,
    GenericDetailViewMixin,
):
    model = User
    template_name = "users/user_detail.html"
    form_class = UserUpdateForm


class UserUpdateView(
    PlatformAdminRequiredMixin,
    GenericUpdateViewMixin,
):
    model = User
    form_class = UserUpdateForm
    template_name = "include/object_form.html"
    success_url = reverse_lazy("users:user_list")

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)

        if obj.is_superuser and not self.request.user.is_superuser:
            raise PermissionDenied(
                "You cannot modify a superuser account."
            )

        return obj


class UserDeleteView(
    PlatformAdminRequiredMixin,
    GenericDeleteViewMixin,
):
    model = User
    redirect_url = "users:user_list"

    def post(self, request, *args, **kwargs):
        obj = get_object_or_404(User, pk=kwargs["pk"])

        if obj.pk == request.user.pk:
            raise PermissionDenied("You cannot delete your own account.")

        if obj.is_superuser and not request.user.is_superuser:
            raise PermissionDenied(
                "You cannot delete a superuser account."
            )

        obj.delete()

        messages.success(
            request,
            "User account deleted successfully.",
        )
        return redirect(self.redirect_url)

    def get(self, request, *args, **kwargs):
        # Never delete an account through a GET request.
        from django.http import HttpResponseNotAllowed
        return HttpResponseNotAllowed(["POST"])


class UserPasswordResetView(
    PlatformAdminRequiredMixin,
    View,
):
    template_name = "users/password_reset.html"

    def get_user(self):
        user = get_object_or_404(User, pk=self.kwargs["pk"])

        if user.is_superuser and not self.request.user.is_superuser:
            raise PermissionDenied(
                "You cannot reset a superuser's password."
            )

        return user

    def get(self, request, *args, **kwargs):
        user = self.get_user()
        form = SetPasswordForm(user=user)

        return render(
            request,
            self.template_name,
            {"form": form, "object": user},
        )

    def post(self, request, *args, **kwargs):
        user = self.get_user()
        form = SetPasswordForm(user=user, data=request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "User password has been reset successfully.",
            )
            return redirect("users:user_detail", pk=user.pk)

        return render(
            request,
            self.template_name,
            {"form": form, "object": user},
        )