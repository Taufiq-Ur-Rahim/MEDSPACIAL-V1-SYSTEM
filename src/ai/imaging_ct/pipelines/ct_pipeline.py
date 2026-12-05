import hashlib
import json
import uuid
from pathlib import Path

from django.conf import settings

from src.ai.ai_platform.contracts import (
    ArtifactSpec,
    PipelineResult,
)
from src.ai.ai_platform.pipelines.base import BasePipeline

from src.ai.imaging_ct.exceptions import CTImagingError
from src.ai.imaging_ct.measurements.anatomy import (
    measure_segmentation_file,
)
from src.ai.imaging_ct.preprocessing.dicom_loader import (
    load_ct_volume,
)
from src.ai.imaging_ct.preprocessing.volume_builder import (
    build_sitk_volume,
    save_nifti,
)
from src.ai.imaging_ct.reconstruction.mesh import (
    create_surface_mesh,
)
from src.ai.imaging_ct.reconstruction.volume import (
    get_volume_metadata,
)
from src.ai.imaging_ct.inference.segmentation import (
    run_ct_segmentation,
)


class CTTotalSegmentatorPipeline(BasePipeline):
    key = "ct.totalsegmentator"
    supported_modalities = ("ct",)
    task_type = "segmentation"

    def validate(self, context):
        super().validate(context)

        series = context.imaging_series

        if series is None:
            raise CTImagingError(
                "A DICOM ImagingSeries is required for CT processing."
            )

        if series.organization_id != context.job.organization_id:
            raise CTImagingError(
                "The CT series belongs to a different organizations."
            )

        if series.study_id != context.study.pk:
            raise CTImagingError(
                "The CT series does not belong to this Study."
            )

        if str(series.modality).lower() != "ct":
            raise CTImagingError(
                "The selected ImagingSeries is not a CT series."
            )

        if series.import_status != series.ImportStatus.READY:
            raise CTImagingError(
                "The DICOM series is not ready for processing."
            )

    @staticmethod
    def _private_root():
        root = getattr(
            settings,
            "PRIVATE_IMAGING_ROOT",
            settings.BASE_DIR / "private_imaging",
        )

        root = Path(root).resolve()
        root.mkdir(parents=True, exist_ok=True)

        return root

    @staticmethod
    def _checksum(path):
        digest = hashlib.sha256()

        with open(path, "rb") as file_handle:
            for chunk in iter(
                lambda: file_handle.read(1024 * 1024),
                b"",
            ):
                digest.update(chunk)

        return digest.hexdigest()

    @staticmethod
    def _artifact_spec(
        *,
        root,
        path,
        name,
        artifact_type,
        mime_type,
        metadata=None,
    ):
        path = Path(path).resolve()
        root = Path(root).resolve()

        # Prevent accidental registration of a file outside private storage.
        if not path.is_relative_to(root):
            raise CTImagingError(
                "Generated artifact is outside private imaging storage."
            )

        relative_key = path.relative_to(root).as_posix()

        return ArtifactSpec(
            name=name,
            artifact_type=artifact_type,
            storage_key=relative_key,
            mime_type=mime_type,
            checksum_sha256=CTTotalSegmentatorPipeline._checksum(path),
            size_bytes=path.stat().st_size,
            metadata=metadata or {},
        )

    @staticmethod
    def _write_json(path, data):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)

        with path.open("w", encoding="utf-8") as file_handle:
            json.dump(
                data,
                file_handle,
                indent=2,
                ensure_ascii=False,
            )

        return path

    def run(self, context):
        job = context.job
        series = context.imaging_series

        root = self._private_root()

        # Random identifiers prevent patient names or accession numbers
        # from appearing in generated storage paths.
        job_directory = (
            root
            / "ai_artifacts"
            / str(job.organization_id)
            / str(uuid.uuid4())
        )

        job_directory.mkdir(
            parents=True,
            exist_ok=False,
        )

        volume_directory = job_directory / "volume"
        segmentation_directory = job_directory / "segmentation"
        mesh_directory = job_directory / "meshes"
        metrics_directory = job_directory / "metrics"

        for directory in (
            volume_directory,
            segmentation_directory,
            mesh_directory,
            metrics_directory,
        ):
            directory.mkdir(parents=True, exist_ok=True)

        artifacts = []
        metrics = []

        try:
            if context.report_progress:
                context.report_progress(5)

            # 1. Decode, validate and order the original DICOM slices.
            volume_data = load_ct_volume(series)

            if context.report_progress:
                context.report_progress(20)

            # 2. Construct the physical 3D CT volume.
            ct_image = build_sitk_volume(volume_data)

            ct_volume_path = volume_directory / "ct_volume.nii.gz"
            save_nifti(ct_image, ct_volume_path)

            volume_metadata = get_volume_metadata(volume_data)

            artifacts.append(
                self._artifact_spec(
                    root=root,
                    path=ct_volume_path,
                    name="Original CT Volume",
                    artifact_type="other",
                    mime_type="application/gzip",
                    metadata={
                        **volume_metadata,
                        "description": (
                            "Reconstructed CT volume in Hounsfield Units. "
                            "Derived from original DICOM pixel data."
                        ),
                    },
                )
            )

            if context.report_progress:
                context.report_progress(30)

            # 3. Read model execution configuration.
            model_configuration = (
                job.model_version.configuration or {}
            )

            parameters = context.parameters or {}

            fast = parameters.get(
                "fast",
                model_configuration.get("fast", False),
            )

            device = parameters.get(
                "device",
                model_configuration.get("device", "cpu"),
            )

            task = parameters.get(
                "task",
                model_configuration.get("task"),
            )

            if device not in ("cpu", "gpu", "mps"):
                raise CTImagingError(
                    "Unsupported TotalSegmentator device. "
                    "Use cpu, gpu, or mps."
                )

            # 4. AI segmentation on the actual 3D CT volume.
            masks = run_ct_segmentation(
                input_volume=ct_volume_path,
                output_directory=segmentation_directory,
                fast=bool(fast),
                device=device,
                task=task,
            )

            if context.report_progress:
                context.report_progress(70)

            # 5. Generate geometric measurements and meshes.
            for index, mask_path in enumerate(masks):
                mask_path = Path(mask_path)

                mask_metadata = {
                    "structure": mask_path.name,
                    "model": "TotalSegmentator",
                    "model_version": str(job.model_version.version),
                    "modality": "ct",
                    "coordinate_system": "DICOM_LPS",
                }

                artifacts.append(
                    self._artifact_spec(
                        root=root,
                        path=mask_path,
                        name=f"Segmentation - {mask_path.stem}",
                        artifact_type="segmentation_mask",
                        mime_type="application/gzip",
                        metadata=mask_metadata,
                    )
                )

                structure_metrics = measure_segmentation_file(
                    mask_path,
                    volume_data["spacing"],
                )

                metrics.append(structure_metrics)

                mesh_path = (
                    mesh_directory
                    / f"{mask_path.stem}.stl"
                )

                mesh_result = create_surface_mesh(
                    mask_path,
                    mesh_path,
                )

                if mesh_result is not None:
                    artifacts.append(
                        self._artifact_spec(
                            root=root,
                            path=mesh_path,
                            name=f"3D Mesh - {mask_path.stem}",
                            artifact_type="mesh",
                            mime_type="model/stl",
                            metadata={
                                **mask_metadata,
                                "vertex_count": mesh_result["vertex_count"],
                                "face_count": mesh_result["face_count"],
                                "unit": "mm",
                                "coordinate_system": "DICOM_LPS",
                            },
                        )
                    )

                if context.report_progress:
                    progress = 70 + int(
                        20 * ((index + 1) / max(len(masks), 1))
                    )
                    context.report_progress(min(progress, 90))

            # 6. Save structured measurements.
            metrics_path = (
                metrics_directory / "anatomy_metrics.json"
            )

            self._write_json(
                metrics_path,
                {
                    "modality": "ct",
                    "source": "TotalSegmentator",
                    "model_version": str(job.model_version.version),
                    "measurements": metrics,
                    "clinical_note": (
                        "Automated segmentation-derived geometric "
                        "measurements. Require qualified review."
                    ),
                },
            )

            artifacts.append(
                self._artifact_spec(
                    root=root,
                    path=metrics_path,
                    name="CT Anatomy Measurements",
                    artifact_type="metrics",
                    mime_type="application/json",
                    metadata={
                        "measurement_count": len(metrics),
                    },
                )
            )

            if context.report_progress:
                context.report_progress(95)

            summary = {
                "modality": "ct",
                "pipeline": self.key,
                "model": "TotalSegmentator",
                "model_version": str(job.model_version.version),
                "series_id": series.pk,
                "slice_count": volume_data["slice_count"],
                "volume_dimensions_zyx": volume_metadata[
                    "dimensions_zyx"
                ],
                "spacing_xyz_mm": volume_metadata[
                    "spacing_xyz_mm"
                ],
                "segmentation_count": len(masks),
                "measurement_count": len(metrics),
                "mesh_count": sum(
                    1
                    for artifact in artifacts
                    if artifact.artifact_type == "mesh"
                ),
                "device": device,
                "fast_mode": bool(fast),
                "clinical_review_required": True,
            }

            if context.report_progress:
                context.report_progress(99)

            return PipelineResult(
                summary=summary,
                artifacts=artifacts,
            )

        except Exception as exc:
            # The dispatcher marks the job failed. Keep the original
            # exception available in the failure message.
            if isinstance(exc, CTImagingError):
                raise

            raise CTImagingError(
                f"CT processing failed: {exc}"
            ) from exc