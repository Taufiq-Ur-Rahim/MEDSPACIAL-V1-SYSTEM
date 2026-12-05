
from ..exceptions import ModelVersionNotFound
from ..models import AIModel, AIModelVersion


class ModelRegistry:
    """Database-backed registry for AI adapters and versions."""

    @staticmethod
    def get_model(key):
        return AIModel.objects.filter(
            key=key,
            is_active=True,
        ).first()

    @staticmethod
    def get_version(
            *,
            model_key,
            modality,
            task_type,
            version=None,
    ):
        queryset = AIModelVersion.objects.filter(
            model__key=model_key,
            model__is_active=True,
            modality=modality,
            task_type=task_type,
            is_active=True,
        ).select_related("model")

        if version:
            result = queryset.filter(version=version).first()
        else:
            result = (
                    queryset.filter(is_default=True).first()
                    or queryset.order_by("-created_at").first()
            )

        if result is None:
            raise ModelVersionNotFound(
                f"No compatible model version found for "
                f"{model_key}, {modality}, {task_type}."
            )

        return result

    @staticmethod
    def compatible_versions(*, modality, task_type):
        return (
            AIModelVersion.objects.filter(
                model__is_active=True,
                is_active=True,
                modality=modality,
                task_type=task_type,
            )
            .select_related("model")
            .order_by("model__name", "-created_at")
        )
