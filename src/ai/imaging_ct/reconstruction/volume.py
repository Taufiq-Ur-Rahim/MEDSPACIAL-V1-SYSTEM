import numpy as np


DEFAULT_CT_PRESETS = {
    "soft_tissue": {
        "window": 400,
        "level": 40,
    },
    "lung": {
        "window": 1500,
        "level": -600,
    },
    "bone": {
        "window": 2000,
        "level": 500,
    },
}


def window_level(volume_hu, window, level):
    """
    Create an 8-bit display volume from HU values.

    This is for visualization only. It must not be used as the
    source volume for measurements or segmentation.
    """
    volume = np.asarray(volume_hu, dtype=np.float32)

    if window <= 0:
        raise ValueError("Window width must be positive.")

    lower = level - (window / 2.0)
    upper = level + (window / 2.0)

    clipped = np.clip(volume, lower, upper)

    normalized = (
        (clipped - lower)
        / (upper - lower)
        * 255.0
    )

    return normalized.astype(np.uint8)


def get_volume_metadata(volume_data):
    volume = volume_data["volume_hu"]

    return {
        "dimensions_zyx": [
            int(value)
            for value in volume.shape
        ],
        "spacing_xyz_mm": [
            float(value)
            for value in volume_data["spacing"]
        ],
        "origin_lps_mm": [
            float(value)
            for value in volume_data["origin"]
        ],
        "slice_count": int(volume_data["slice_count"]),
        "rows": int(volume_data["rows"]),
        "columns": int(volume_data["columns"]),
        "intensity_unit": "HU",
        "display_presets": DEFAULT_CT_PRESETS,
    }