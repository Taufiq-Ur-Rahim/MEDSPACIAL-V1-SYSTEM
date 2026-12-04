
from abc import ABC, abstractmethod

from ..contracts import PipelineContext, PipelineResult
from ..exceptions import PipelineExecutionError


class BasePipeline(ABC):
    """
    Base contract for modality-specific AI pipelines.

    CT, MRI and disease-detection modules should subclass this class.
    """

    key = None
    supported_modalities = ()
    task_type = None

    def validate(self, context: PipelineContext):
        if not self.key:
            raise PipelineExecutionError(
                "Pipeline must define a unique key."
            )

        if context.study.modality not in self.supported_modalities:
            raise PipelineExecutionError(
                f"Pipeline {self.key} does not support "
                f"{context.study.modality}."
            )

        if context.job.pipeline_key != self.key:
            raise PipelineExecutionError(
                "The job pipeline key does not match this pipeline."
            )

        if context.job.model_version.task_type != self.task_type:
            raise PipelineExecutionError(
                "The selected model task does not match this pipeline."
            )

        if context.job.model_version.modality != context.study.modality:
            raise PipelineExecutionError(
                "The model modality does not match the Study."
            )

    @abstractmethod
    def run(self, context: PipelineContext) -> PipelineResult:
        """Execute the pipeline and return standardized outputs."""
        raise NotImplementedError
