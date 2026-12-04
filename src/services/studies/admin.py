
from django.contrib import admin

from .models import Study


@admin.register(Study)
class StudyAdmin(admin.ModelAdmin):
    list_display = (
        "accession_number",
        "patient",
        "organization",
        "modality",
        "study_description",
        "study_date",
        "priority",
        "status",
    )

    list_filter = (
        "modality",
        "status",
        "priority",
        "contrast_used",
        "organization",
        "study_date",
    )

    search_fields = (
        "accession_number",
        "patient__patient_number",
        "patient__first_name",
        "patient__last_name",
        "study_description",
        "body_region",
    )

    autocomplete_fields = (
        "organization",
        "patient",
        "referring_doctor",
        "assigned_technician",
        "created_by",
        "updated_by",
        "cancelled_by",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
        "cancelled_at",
    )

    list_select_related = (
        "organization",
        "patient",
        "referring_doctor",
        "assigned_technician",
        "created_by",
    )

    date_hierarchy = "study_date"
