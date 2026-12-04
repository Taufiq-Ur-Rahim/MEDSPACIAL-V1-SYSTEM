
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import (
    LoginRequiredMixin,
    UserPassesTestMixin,
)
from django.contrib.auth.views import PasswordChangeView
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import (
    ListView,
    CreateView,
    DetailView,
    UpdateView,
    DeleteView,
)

from src.services.users.filters import UserFilter
from src.services.users.forms import (
    UserRegistrationForm,
    UserUpdateForm,
    UserProfileForm,
    UserPasswordChangeForm,
)


User = get_user_model()


class PlatformAdminRequiredMixin(
    LoginRequiredMixin,
    UserPassesTestMixin,
):
    """
    Restricts platform management views to platform administrators.
    """

    def test_func(self):
        return self.request.user.is_platform_admin


class CrossAuthView(LoginRequiredMixin, View):
    """
    Routes authenticated users to the appropriate platform destination.

    Organization-specific routing will be handled separately.
    """

    def get(self, request, *args, **kwargs):

        if request.user.is_staff:
            return redirect("admin:index")

        return redirect(settings.LOGIN_REDIRECT_URL)


class UserListView(PlatformAdminRequiredMixin, ListView):
    model = User
    template_name = "users/user_list.html"
    context_object_name = "users"
    paginate_by = 20
    ordering = ("-date_joined",)

    def get_queryset(self):
        queryset = super().get_queryset().order_by(
            "-date_joined"
        )

        self.filterset = UserFilter(
            self.request.GET,
            queryset=queryset,
        )

        return self.filterset.qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["filter"] = self.filterset

        return context


class UserCreateView(
    PlatformAdminRequiredMixin,
    CreateView,
):
    model = User
    form_class = UserRegistrationForm
    template_name = "users/user_form.html"
    success_url = reverse_lazy("users:user_list")

    def form_valid(self, form):
        messages.success(
            self.request,
            "User account created successfully.",
        )

        return super().form_valid(form)


class UserDetailView(
    PlatformAdminRequiredMixin,
    DetailView,
):
    model = User
    template_name = "users/user_detail.html"
    context_object_name = "user"


class UserUpdateView(
    PlatformAdminRequiredMixin,
    UpdateView,
):
    model = User
    form_class = UserUpdateForm
    template_name = "users/user_form.html"
    success_url = reverse_lazy("users:user_list")

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)

        if obj.is_superuser and not self.request.user.is_superuser:
            raise PermissionDenied(
                "You cannot modify a superuser account."
            )

        return obj

    def form_valid(self, form):
        messages.success(
            self.request,
            "User account updated successfully.",
        )

        return super().form_valid(form)


class UserDeleteView(
    PlatformAdminRequiredMixin,
    DeleteView,
):
    model = User
    template_name = "users/user_confirm_delete.html"
    success_url = reverse_lazy("users:user_list")

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)

        if obj.pk == self.request.user.pk:
            raise PermissionDenied(
                "You cannot delete your own account."
            )

        if obj.is_superuser and not self.request.user.is_superuser:
            raise PermissionDenied(
                "You cannot delete a superuser account."
            )

        return obj

    def form_valid(self, form):
        messages.success(
            self.request,
            "User account deleted successfully.",
        )

        return super().form_valid(form)


class UserAccountUpdateView(
    LoginRequiredMixin,
    UpdateView,
):
    """
    Allows users to update their own basic profile.
    """

    model = User
    form_class = UserProfileForm
    template_name = "users/account_update.html"
    success_url = reverse_lazy("users:account_update")

    def get_object(self, queryset=None):
        return self.request.user

    def form_valid(self, form):
        messages.success(
            self.request,
            "Your profile has been updated successfully.",
        )

        return super().form_valid(form)


class UserPasswordChangeView(
    LoginRequiredMixin,
    PasswordChangeView,
):
    form_class = UserPasswordChangeForm
    template_name = "users/password_change_form.html"
    success_url = reverse_lazy("users:password_change_done")

    def form_valid(self, form):
        messages.success(
            self.request,
            "Your password has been changed successfully.",
        )

        return super().form_valid(form)


class UserPasswordChangeDoneView(LoginRequiredMixin, View):

    def get(self, request, *args, **kwargs):
        return redirect("users:account_update")


class UserPasswordResetView(
    PlatformAdminRequiredMixin,
    View,
):
    """
    Allows a platform administrator to set another user's password.

    This does not expose the existing password.
    """

    template_name = "users/password_reset.html"

    def get_user(self):
        user = get_object_or_404(
            User,
            pk=self.kwargs["pk"],
        )

        if user.is_superuser and not self.request.user.is_superuser:
            raise PermissionDenied(
                "You cannot reset a superuser's password."
            )

        return user

    def get(self, request, *args, **kwargs):
        from django.contrib.auth.forms import SetPasswordForm

        user = self.get_user()

        form = SetPasswordForm(user=user)

        return self.render_page(user, form)

    def post(self, request, *args, **kwargs):
        from django.contrib.auth.forms import SetPasswordForm

        user = self.get_user()

        form = SetPasswordForm(
            user=user,
            data=request.POST,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "User password has been reset successfully.",
            )

            return redirect(
                "users:user_detail",
                pk=user.pk,
            )

        return self.render_page(user, form)

    def render_page(self, user, form):
        from django.shortcuts import render

        return render(
            self.request,
            self.template_name,
            {
                "form": form,
                "object": user,
            },
        )
