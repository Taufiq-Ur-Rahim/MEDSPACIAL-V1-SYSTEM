
from django.contrib.auth.models import AbstractUser
from django.db import models

from django_resized import ResizedImageField

from src.core.bll import get_action_urls


class User(AbstractUser):
    """
    Platform-level user identity.

    Organization-specific roles and permissions are intentionally managed
    through OrganizationMembership, not through this model.
    """

    class PlatformRole(models.TextChoices):
        PLATFORM_ADMIN = "platform_admin", "Platform Administrator"
        PLATFORM_USER = "platform_user", "Platform User"

    email = models.EmailField(
        unique=True,
        max_length=254,
        help_text="A unique email address used for authentication.",
    )

    platform_role = models.CharField(
        max_length=30,
        choices=PlatformRole.choices,
        default=PlatformRole.PLATFORM_USER,
        db_index=True,
        help_text="Platform-level access role. Hospital roles are managed separately.",
    )

    profile_image = ResizedImageField(
        upload_to="users/profiles/",
        size=[250, 250],
        quality=80,
        force_format="PNG",
        crop=["middle", "center"],
        null=True,
        blank=True,
    )

    phone_number = models.CharField(
        max_length=30,
        blank=True,
        help_text="Optional contact number, including country code.",
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    allowed_actions = ["detail"]

    class Meta:
        ordering = ["-date_joined"]
        verbose_name = "User"
        verbose_name_plural = "Users"

    def __str__(self):
        return self.get_full_name_or_username()

    def get_full_name_or_username(self):
        full_name = self.get_full_name().strip()
        return full_name or self.username or self.email

    @property
    def get_display_fields(self):
        return [
            "profile_image",
            "username",
            "first_name",
            "last_name",
            "email",
            "phone_number",
            "platform_role",
            "is_active",
            "date_joined",
        ]

    def get_action_urls(self, user):
        return get_action_urls(self, user, False)

    @property
    def is_platform_admin(self):
        return (
            self.is_authenticated
            and (
                self.is_superuser
                or self.platform_role == self.PlatformRole.PLATFORM_ADMIN
            )
        )
