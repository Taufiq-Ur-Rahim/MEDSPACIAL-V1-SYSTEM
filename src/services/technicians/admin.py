from django.contrib import admin
from .models import Technician


@admin.register(Technician)
class TechnicianAdmin(admin.ModelAdmin):
    list_display = (
        "full_name", "organization", "employee_id", "department",
        "designation", "status", "created_at",
    )
    list_filter = ("status", "department", "organization")
    search_fields = (
        "first_name", "last_name", "employee_id", "certification",
        "certification_number", "email", "organization__name",
    )
    autocomplete_fields = ("organization", "user", "created_by")
    readonly_fields = ("created_at", "updated_at")
    list_select_related = ("organization", "user", "created_by")
