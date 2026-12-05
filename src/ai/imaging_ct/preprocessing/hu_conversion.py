import numpy as np

from src.ai.imaging_ct.exceptions import HUConversionError


def convert_slice_to_hu(dataset):
    """
    Convert a single CT DICOM slice to Hounsfield Units.

    RescaleSlope and RescaleIntercept are applied per slice.
    The original DICOM dataset is not modified.
    """
    try:
        pixels = dataset.pixel_array.astype(np.float32)

        slope = float(getattr(dataset, "RescaleSlope", 1.0))
        intercept = float(getattr(dataset, "RescaleIntercept", 0.0))

        if not np.isfinite(slope) or not np.isfinite(intercept):
            raise ValueError("Invalid rescale parameters.")

        hu = pixels * slope + intercept

        if not np.all(np.isfinite(hu)):
            raise ValueError("Converted image contains non-finite values.")

        return hu.astype(np.float32, copy=False)

    except Exception as exc:
        raise HUConversionError(
            f"Could not convert CT pixels to HU: {exc}"
        ) from exc


def convert_series_to_hu(ordered_datasets):
    if not ordered_datasets:
        raise HUConversionError("No CT slices were provided.")

    slices = [
        convert_slice_to_hu(dataset)
        for dataset in ordered_datasets
    ]

    try:
        volume = np.stack(slices, axis=0)
    except ValueError as exc:
        raise HUConversionError(
            "CT slices do not have compatible dimensions."
        ) from exc

    return volume