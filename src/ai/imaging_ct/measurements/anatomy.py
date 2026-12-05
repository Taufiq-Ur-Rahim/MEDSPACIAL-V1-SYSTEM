from pathlib import Path

import numpy as np
import SimpleITK as sitk

from .volume_metrics import calculate_mask_volume_ml


def measure_segmentation_file(mask_path, spacing_xyz):
    """
    Calculate volume metrics for one TotalSegmentator output mask.

    Measurements are geometric calculations over the generated mask.
    They are not a diagnosis or a substitute for clinical review.
    """
    mask_path = Path(mask_path)

    mask_image = sitk.ReadImage(str(mask_path))
    mask_array = sitk.GetArrayFromImage(mask_image) > 0

    metrics = calculate_mask_volume_ml(
        mask_array,
        spacing_xyz,
    )

    return {
        "structure": mask_path.stem,
        "source": "TotalSegmentator",
        "measurement": "segmented_volume",
        "unit": "mL",
        **metrics,
    }