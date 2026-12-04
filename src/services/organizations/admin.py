from django.contrib import admin

from src.services.organizations.models import (
    Organization,
    OrganizationMember,
)


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "owned_by",
        "email",
        "phone",
        "verification_status",
        "is_active",
        "is_completed",
        "created_on",
    )

    list_filter = (
        "verification_status",
        "is_active",
        "is_completed",
        "country",
        "state",
        "created_on",
    )

    search_fields = (
        "name",
        "email",
        "phone",
        "tagline",
        "license_number",
        "owned_by__email",
        "owned_by__username",
    )

    readonly_fields = (
        "created_on",
        "updated_on",
    )

    ordering = ("-created_on",)

    list_select_related = (
        "owned_by",
        "country",
        "state",
        "city",
    )

    fieldsets = (
        (
            "Organization Identity",
            {
                "fields": (
                    "thumbnail_image",
                    "name",
                    "tagline",
                    "accreditation",
                    "established_year",
                )
            },
        ),
        (
            "Organization Information",
            {
                "fields": (
                    "description",
                    "content",
                )
            },
        ),
        (
            "Contact Information",
            {
                "fields": (
                    "phone",
                    "email",
                    "address",
                    "country",
                    "state",
                    "city",
                )
            },
        ),
        (
            "License and Documents",
            {
                "fields": (
                    "license_number",
                    "license_expiry_date",
                    "license_document",
                    "other_documents",
                )
            },
        ),
        (
            "Verification",
            {
                "fields": (
                    "verification_status",
                    "verification_notes",
                )
            },
        ),
        (
            "Administration",
            {
                "fields": (
                    "owned_by",
                    "is_active",
                    "is_completed",
                    "note",
                )
            },
        ),
        (
            "Timestamps",
            {
                "fields": (
                    "created_on",
                    "updated_on",
                )
            },
        ),
    )


@admin.register(OrganizationMember)
class OrganizationMemberAdmin(admin.ModelAdmin):
    list_display = (
        "organization",
        "user",
        "role",
        "is_active",
        "invited_by",
        "joined_at",
    )

    list_filter = (
        "role",
        "is_active",
        "joined_at",
    )

    search_fields = (
        "organization__name",
        "user__email",
        "user__username",
        "user__first_name",
        "user__last_name",
    )

    readonly_fields = (
        "joined_at",
        "updated_at",
    )

    list_select_related = (
        "organization",
        "user",
        "invited_by",
    )

    ordering = (
        "organization__name",
        "role",
        "user__email",
    )

    fieldsets = (
        (
            "Membership",
            {
                "fields": (
                    "organization",
                    "user",
                    "role",
                    "is_active",
                )
            },
        ),
        (
            "Permissions",
            {
                "fields": (
                    "permissions",
                )
            },
        ),
        (
            "Invitation and Timestamps",
            {
                "fields": (
                    "invited_by",
                    "joined_at",
                    "updated_at",
                )
            },
        ),
    )

    def has_delete_permission(self, request, obj=None):
        # Protect the Primary Admin membership from accidental deletion.
        if obj and obj.role == OrganizationMember.Role.PRIMARY_ADMIN:
            return False

        return super().has_delete_permission(request, obj)