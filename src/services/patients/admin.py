
from django.contrib import admin

from .models import Patient


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = (
        "patient_number",
        "first_name",
        "last_name",
        "organization",
        "gender",
        "phone_number",
        "status",
        "created_at",
    )

    list_filter = (
        "status",
        "gender",
        "blood_group",
        "organization",
        "created_at",
    )

    search_fields = (
        "patient_number",
        "first_name",
        "middle_name",
        "last_name",
        "email",
        "phone_number",
        "alternate_phone_number",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    list_select_related = (
        "organization",
        "created_by",
    )

    ordering = (
        "first_name",
        "last_name",
    )

    date_hierarchy = "created_at"

    fieldsets = (
        (
            "Organization & Registration",
            {
                "fields": (
                    "organization",
                    "patient_number",
                    "status",
                )
            },
        ),
        (
            "Personal Information",
            {
                "fields": (
                    "first_name",
                    "middle_name",
                    "last_name",
                    "date_of_birth",
                    "gender",
                    "blood_group",
                )
            },
        ),
        (
            "Contact Information",
            {
                "fields": (
                    "email",
                    "phone_number",
                    "alternate_phone_number",
                    "address",
                    "city",
                    "state",
                    "postal_code",
                    "country",
                )
            },
        ),
        (
            "Emergency Contact",
            {
                "fields": (
                    "emergency_contact_name",
                    "emergency_contact_relationship",
                    "emergency_contact_phone",
                )
            },
        ),
        (
            "Medical Information",
            {
                "fields": (
                    "known_allergies",
                    "medical_notes",
                )
            },
        ),
        (
            "Audit Information",
            {
                "fields": (
                    "created_by",
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )
