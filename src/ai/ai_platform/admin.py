
from django.contrib import admin

from .models import (
    AIModel,
    AIModelVersion,
    ModelEvaluation,
    ProcessingArtifact,
    ProcessingJob,
)


class AIModelVersionInline(admin.TabularInline):
    model = AIModelVersion
    extra = 0
    show_change_link = True


@admin.register(AIModel)
class AIModelAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "key",
        "provider",
        "is_active",
        "created_at",
    )

    list_filter = ("is_active", "provider")
    search_fields = ("name", "key", "provider")
    readonly_fields = ("created_at", "updated_at")

    inlines = [AIModelVersionInline]


@admin.register(AIModelVersion)
class AIModelVersionAdmin(admin.ModelAdmin):
    list_display = (
        "model",
        "version",
        "modality",
        "task_type",
        "is_default",
        "is_active",
    )

    list_filter = (
        "modality",
        "task_type",
        "is_default",
        "is_active",
    )

    search_fields = (
        "model__name",
        "model__key",
        "version",
    )


@admin.register(ProcessingJob)
class ProcessingJobAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "organization",
        "study",
        "pipeline_key",
        "status",
        "priority",
        "progress",
        "created_at",
    )

    list_filter = (
        "status",
        "priority",
        "model_version__modality",
        "created_at",
    )

    search_fields = (
        "id",
        "study__accession_number",
        "organization__name",
        "pipeline_key",
    )

    readonly_fields = (
        "id",
        "created_at",
        "updated_at",
        "started_at",
        "completed_at",
    )


@admin.register(ProcessingArtifact)
class ProcessingArtifactAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "artifact_type",
        "organization",
        "study",
        "job",
        "created_at",
    )

    list_filter = ("artifact_type", "created_at")
    search_fields = ("name", "study__accession_number")


@admin.register(ModelEvaluation)
class ModelEvaluationAdmin(admin.ModelAdmin):
    list_display = (
        "model_version",
        "dataset_name",
        "modality",
        "sample_count",
        "evaluated_at",
    )

    list_filter = ("modality", "evaluated_at")
    search_fields = (
        "model_version__model__name",
        "dataset_name",
    )
