from threading import RLock

from .registry import PipelineRegistry
from ..inference.dispatcher import InferenceDispatcher


_lock = RLock()
_registry = PipelineRegistry()
_dispatcher = InferenceDispatcher(_registry)


def get_pipeline_registry():
    return _registry


def get_inference_dispatcher():
    return _dispatcher


def register_pipeline(pipeline):
    """
    Register a pipeline once.

    Django AppConfig.ready() can be called more than once in some
    development/test situations, so registration is idempotent here.
    """
    with _lock:
        if pipeline.key not in _registry.keys():
            _registry.register(pipeline)