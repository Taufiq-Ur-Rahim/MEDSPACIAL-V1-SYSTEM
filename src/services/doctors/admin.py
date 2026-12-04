from django.contrib import admin
from .models import Doctor


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = (
        "full_name", "organization", "registration_number",
        "specialization", "department", "status", "created_at",
    )
    list_filter = ("status", "specialization", "organization")
    search_fields = (
        "first_name", "last_name", "registration_number",
        "email", "phone_number", "organization__name",
    )
    autocomplete_fields = ("organization", "user", "created_by")
    readonly_fields = ("created_at", "updated_at")
    list_select_related = ("organization", "user", "created_by")
