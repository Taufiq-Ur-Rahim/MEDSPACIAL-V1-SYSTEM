from django.contrib import admin

from .models import ImagingSeries, ImagingInstance


class ImagingInstanceInline(admin.TabularInline):
    model = ImagingInstance
    extra = 0
    can_delete = False
    show_change_link = True

    fields = (
        "sop_instance_uid",
        "instance_number",
        "checksum_sha256",
        "file_size_bytes",
        "created_at",
    )

    readonly_fields = fields


@admin.register(ImagingSeries)
class ImagingSeriesAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "study",
        "modality",
        "series_description",
        "instance_count",
        "import_status",
        "uploaded_at",
    )

    list_filter = (
        "modality",
        "import_status",
        "uploaded_at",
    )

    search_fields = (
        "series_instance_uid",
        "study_instance_uid",
        "study__accession_number",
        "study__patient__patient_number",
    )

    readonly_fields = (
        "organization",
        "study",
        "study_instance_uid",
        "series_instance_uid",
        "modality",
        "series_number",
        "series_description",
        "rows",
        "columns",
        "pixel_spacing",
        "image_orientation_patient",
        "image_position_patient",
        "slice_thickness",
        "spacing_between_slices",
        "frame_of_reference_uid",
        "import_status",
        "import_error",
        "instance_count",
        "total_size_bytes",
        "uploaded_by",
        "uploaded_at",
        "updated_at",
    )

    inlines = [ImagingInstanceInline]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(ImagingInstance)
class ImagingInstanceAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "series",
        "instance_number",
        "file_size_bytes",
        "created_at",
    )

    search_fields = (
        "sop_instance_uid",
        "checksum_sha256",
        "series__series_instance_uid",
    )

    readonly_fields = (
        "organization",
        "series",
        "sop_instance_uid",
        "sop_class_uid",
        "instance_number",
        "transfer_syntax_uid",
        "checksum_sha256",
        "file_size_bytes",
        "rows",
        "columns",
        "pixel_spacing",
        "image_orientation_patient",
        "image_position_patient",
        "slice_thickness",
        "image_type",
        "metadata",
        "created_at",
    )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False