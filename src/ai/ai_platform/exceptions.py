class AIPlatformError(Exception):
    """Base exception for AI Platform errors."""


class ModelVersionNotFound(AIPlatformError):
    """No compatible active model version was found."""


class PipelineNotFound(AIPlatformError):
    """Requested pipeline is not registered."""


class PipelineAlreadyRegistered(AIPlatformError):
    """A pipeline key is already registered."""


class PipelineExecutionError(AIPlatformError):
    """A pipeline execution failed."""