from django.apps import AppConfig


class CTImagingConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "src.ai.imaging_ct"
    label = "imaging_ct"
    verbose_name = "CT Imaging Engine"

    def ready(self):
        from src.ai.ai_platform.pipelines.runtime import register_pipeline
        from .pipelines.ct_pipeline import CTTotalSegmentatorPipeline

        register_pipeline(CTTotalSegmentatorPipeline())