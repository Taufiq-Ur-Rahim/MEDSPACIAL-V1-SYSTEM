import shutil
import subprocess
import sys
from pathlib import Path

from django.conf import settings

from src.ai.imaging_ct.exceptions import SegmentationError

from .model_adapter import CTModelAdapter


class TotalSegmentatorAdapter(CTModelAdapter):
    """
    Runs the installed TotalSegmentator Python package.

    The input must be a valid 3D NIfTI CT volume.
    """

    def __init__(self, timeout_seconds=None):
        self.timeout_seconds = timeout_seconds or getattr(
            settings,
            "CT_SEGMENTATION_TIMEOUT",
            7200,
        )

    def _validate_installation(self):
        try:
            import totalsegmentator  # noqa: F401
        except ImportError as exc:
            raise SegmentationError(
                "TotalSegmentator is not installed in this Python environment."
            ) from exc

    def segment(
        self,
        input_volume,
        output_directory,
        *,
        fast=False,
        device="gpu",
        task=None,
    ):
        self._validate_installation()

        input_volume = Path(input_volume).resolve()
        output_directory = Path(output_directory).resolve()

        if not input_volume.is_file():
            raise SegmentationError("The input CT volume does not exist.")

        output_directory.mkdir(
            parents=True,
            exist_ok=True,
        )

        executable = shutil.which("TotalSegmentator")

        if executable:
            command = [
                executable,
                "-i",
                str(input_volume),
                "-o",
                str(output_directory),
                "--device",
                device,
            ]
        else:
            command = [
                sys.executable,
                "-m",
                "totalsegmentator",
                "-i",
                str(input_volume),
                "-o",
                str(output_directory),
                "--device",
                device,
            ]

        if fast:
            command.append("--fast")

        if task:
            command.extend(["--task", str(task)])

        try:
            completed = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=self.timeout_seconds,
                check=False,
            )

        except subprocess.TimeoutExpired as exc:
            raise SegmentationError(
                "TotalSegmentator exceeded the configured processing timeout."
            ) from exc

        except OSError as exc:
            raise SegmentationError(
                f"Could not start TotalSegmentator: {exc}"
            ) from exc

        if completed.returncode != 0:
            message = (
                completed.stderr[-4000:]
                if completed.stderr
                else completed.stdout[-4000:]
            )

            raise SegmentationError(
                f"TotalSegmentator failed: {message}"
            )

        generated_masks = sorted(
            output_directory.glob("*.nii.gz")
        )

        if not generated_masks:
            raise SegmentationError(
                "TotalSegmentator completed but produced no NIfTI masks."
            )

        return generated_masks