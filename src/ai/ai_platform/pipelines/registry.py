
from ..exceptions import (
    PipelineAlreadyRegistered,
    PipelineNotFound,
)


class PipelineRegistry:
    """In-memory registry of available pipeline implementations."""

    def __init__(self):
        self._pipelines = {}

    def register(self, pipeline):
        key = getattr(pipeline, "key", None)

        if not key:
            raise ValueError("A pipeline must define a key.")

        if key in self._pipelines:
            raise PipelineAlreadyRegistered(
                f"Pipeline '{key}' is already registered."
            )

        self._pipelines[key] = pipeline

    def get(self, key):
        pipeline = self._pipelines.get(key)

        if pipeline is None:
            raise PipelineNotFound(
                f"Pipeline '{key}' is not registered."
            )

        return pipeline

    def unregister(self, key):
        self._pipelines.pop(key, None)

    def keys(self):
        return tuple(self._pipelines.keys())

    def clear(self):
        self._pipelines.clear()
