
from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass
class ArtifactSpec:
    """Description of a generated artifact stored privately."""

    name: str
    artifact_type: str
    storage_key: str
    mime_type: str = ""
    checksum_sha256: str = ""
    size_bytes: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class PipelineResult:
    """Standardized output returned by a processing pipeline."""

    summary: dict[str, Any] = field(default_factory=dict)
    artifacts: list[ArtifactSpec] = field(default_factory=list)


@dataclass
class PipelineContext:
    """Input context supplied to a pipeline."""

    job: Any
    study: Any
    imaging_series: Any
    parameters: dict[str, Any]
    report_progress: Callable[[int], None] | None = None
