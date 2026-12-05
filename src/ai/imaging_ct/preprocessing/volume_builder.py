from pathlib import Path

import numpy as np
import SimpleITK as sitk

from src.ai.imaging_ct.exceptions import ReconstructionError


def build_sitk_volume(volume_data):
    """
    Convert a z,y,x NumPy volume into a SimpleITK image.

    Geometry is retained in physical DICOM coordinates.
    """
    try:
        array = np.asarray(
            volume_data["volume_hu"],
            dtype=np.float32,
        )

        if array.ndim != 3:
            raise ValueError("Expected a three-dimensional CT volume.")

        image = sitk.GetImageFromArray(array)

        image.SetOrigin(volume_data["origin"])
        image.SetSpacing(volume_data["spacing"])
        image.SetDirection(volume_data["direction"])

        return image

    except Exception as exc:
        raise ReconstructionError(
            f"Could not construct the physical CT volume: {exc}"
        ) from exc


def save_nifti(image, destination):
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)

    try:
        sitk.WriteImage(image, str(destination), True)
    except Exception as exc:
        raise ReconstructionError(
            f"Could not save NIfTI volume: {exc}"
        ) from exc

    return destination