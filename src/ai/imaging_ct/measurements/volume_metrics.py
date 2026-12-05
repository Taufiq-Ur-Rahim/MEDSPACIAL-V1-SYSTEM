import numpy as np


def calculate_mask_volume_ml(mask, spacing_xyz):
    """
    Calculate physical volume from a binary 3D mask.

    NumPy mask layout is z,y,x.
    Spacing is supplied as x,y,z in millimetres.
    """
    mask = np.asarray(mask, dtype=bool)

    if mask.ndim != 3:
        raise ValueError("A segmentation mask must be three-dimensional.")

    spacing_x, spacing_y, spacing_z = spacing_xyz

    if min(spacing_xyz) <= 0:
        raise ValueError("Voxel spacing must be positive.")

    voxel_volume_mm3 = (
        float(spacing_x)
        * float(spacing_y)
        * float(spacing_z)
    )

    voxel_count = int(np.count_nonzero(mask))

    volume_mm3 = voxel_count * voxel_volume_mm3
    volume_ml = volume_mm3 / 1000.0

    return {
        "voxel_count": voxel_count,
        "voxel_volume_mm3": voxel_volume_mm3,
        "volume_mm3": volume_mm3,
        "volume_ml": volume_ml,
    }