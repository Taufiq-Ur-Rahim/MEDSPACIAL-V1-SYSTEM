
from django import forms
from django.contrib.auth.forms import (
    UserCreationForm,
    PasswordChangeForm,
)

from src.services.users.models import User


class UserRegistrationForm(UserCreationForm):
    """
    Creates a new platform-level user account.
    """

    email = forms.EmailField(
        max_length=254,
        required=True,
    )

    class Meta:
        model = User
        fields = [
            "email",
            "username",
            "first_name",
            "last_name",
            "phone_number",
            "platform_role",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["email"].widget.attrs.update({
            "class": "form-control",
            "placeholder": "Email address",
        })

        for field in self.fields.values():
            field.widget.attrs.setdefault(
                "class", "form-control"
            )

        self.fields["platform_role"].widget.attrs.update({
            "class": "form-select",
        })

    def clean_email(self):
        email = self.cleaned_data["email"].strip()

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "An account with this email already exists."
            )

        return email

    def save(self, commit=True):
        user = super().save(commit=False)

        user.email = self.cleaned_data["email"].strip()
        user.is_active = True

        if commit:
            user.save()

        return user


class UserUpdateForm(forms.ModelForm):
    """
    Platform administrator account management form.
    """

    class Meta:
        model = User
        fields = [
            "email",
            "username",
            "first_name",
            "last_name",
            "phone_number",
            "profile_image",
            "platform_role",
            "is_active",
        ]

        widgets = {
            "email": forms.EmailInput(
                attrs={"class": "form-control"}
            ),
            "username": forms.TextInput(
                attrs={"class": "form-control"}
            ),
            "first_name": forms.TextInput(
                attrs={"class": "form-control"}
            ),
            "last_name": forms.TextInput(
                attrs={"class": "form-control"}
            ),
            "phone_number": forms.TextInput(
                attrs={"class": "form-control"}
            ),
            "platform_role": forms.Select(
                attrs={"class": "form-select"}
            ),
            "is_active": forms.CheckboxInput(
                attrs={"class": "form-check-input"}
            ),
        }

    def clean_email(self):
        email = self.cleaned_data["email"].strip()

        queryset = User.objects.filter(
            email__iexact=email
        ).exclude(pk=self.instance.pk)

        if queryset.exists():
            raise forms.ValidationError(
                "This email address is already registered."
            )

        return email


class UserProfileForm(forms.ModelForm):
    """
    Allows an authenticated user to update their own profile.

    Platform role and account permissions cannot be changed here.
    """

    class Meta:
        model = User
        fields = [
            "profile_image",
            "username",
            "first_name",
            "last_name",
            "email",
            "phone_number",
        ]

        widgets = {
            "username": forms.TextInput(
                attrs={"class": "form-control"}
            ),
            "first_name": forms.TextInput(
                attrs={"class": "form-control"}
            ),
            "last_name": forms.TextInput(
                attrs={"class": "form-control"}
            ),
            "email": forms.EmailInput(
                attrs={"class": "form-control"}
            ),
            "phone_number": forms.TextInput(
                attrs={"class": "form-control"}
            ),
        }

    def clean_email(self):
        email = self.cleaned_data["email"].strip()

        queryset = User.objects.filter(
            email__iexact=email
        ).exclude(pk=self.instance.pk)

        if queryset.exists():
            raise forms.ValidationError(
                "This email address is already in use."
            )

        return email


class UserAccountStatusForm(forms.ModelForm):
    """
    Changes account activation status.
    """

    class Meta:
        model = User
        fields = ["is_active"]


class UserPasswordChangeForm(PasswordChangeForm):
    """
    Password change form for authenticated users.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            field.widget.attrs.update({
                "class": "form-control",
            })
