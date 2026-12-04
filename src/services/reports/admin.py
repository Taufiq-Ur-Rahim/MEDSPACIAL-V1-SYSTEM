from django.contrib import admin

from .models import Report, ReportAddendum


class ReportAddendumInline(admin.TabularInline):
    model = ReportAddendum
    extra = 0
    can_delete = False
    readonly_fields = ("content", "created_by", "created_at")

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = (
        "report_number",
        "study",
        "organization",
        "status",
        "created_by",
        "finalized_by",
        "created_at",
        "finalized_at",
    )
    list_filter = ("status", "organization", "created_at")
    search_fields = (
        "report_number",
        "study__accession_number",
        "study__patient__patient_number",
        "study__patient__first_name",
        "study__patient__last_name",
    )
    readonly_fields = (
        "report_number",
        "created_by",
        "updated_by",
        "finalized_by",
        "created_at",
        "updated_at",
        "finalized_at",
    )
    inlines = [ReportAddendumInline]

    def get_readonly_fields(self, request, obj=None):
        if obj and obj.status == Report.Status.FINAL:
            return tuple(field.name for field in obj._meta.fields)
        return super().get_readonly_fields(request, obj)

    def has_delete_permission(self, request, obj=None):
        if obj and obj.status == Report.Status.FINAL:
            return False
        return super().has_delete_permission(request, obj)


@admin.register(ReportAddendum)
class ReportAddendumAdmin(admin.ModelAdmin):
    list_display = ("report", "created_by", "created_at")
    search_fields = ("report__report_number", "content")
    readonly_fields = ("report", "content", "created_by", "created_at")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False