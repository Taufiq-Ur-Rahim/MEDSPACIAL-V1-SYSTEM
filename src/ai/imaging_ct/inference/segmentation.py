from pathlib import Path

from src.ai.imaging_ct.adapters.totalsegmentator import (
    TotalSegmentatorAdapter,
)


def run_ct_segmentation(
    input_volume,
    output_directory,
    *,
    fast=False,
    device="gpu",
    task=None,
):
    adapter = TotalSegmentatorAdapter()

    return adapter.segment(
        input_volume=input_volume,
        output_directory=output_directory,
        fast=fast,
        device=device,
        task=task,
    )


def list_segmentation_masks(output_directory):
    output_directory = Path(output_directory)

    return sorted(
        output_directory.glob("*.nii.gz")
    )