import numpy as np

from src.ai.imaging_ct.exceptions import (
    CTGeometryError,
    DICOMSeriesError,
)


def validate_ct_series(instances):
    """
    Validate a collection of decoded DICOM datasets.

    The function intentionally validates geometry before attempting
    to construct a 3D volume.
    """
    if not instances:
        raise DICOMSeriesError("The imaging series contains no DICOM instances.")

    first = instances[0]

    if str(getattr(first, "Modality", "")).upper() != "CT":
        raise DICOMSeriesError("Only CT DICOM series are supported.")

    rows = getattr(first, "Rows", None)
    columns = getattr(first, "Columns", None)

    if not rows or not columns:
        raise DICOMSeriesError("CT image dimensions are missing.")

    orientation = getattr(first, "ImageOrientationPatient", None)
    pixel_spacing = getattr(first, "PixelSpacing", None)

    if orientation is None or len(orientation) != 6:
        raise CTGeometryError("ImageOrientationPatient must contain six values.")

    if pixel_spacing is None or len(pixel_spacing) != 2:
        raise CTGeometryError("PixelSpacing must contain two values.")

    orientation = np.asarray(orientation, dtype=np.float64)
    pixel_spacing = np.asarray(pixel_spacing, dtype=np.float64)

    if not np.all(np.isfinite(orientation)):
        raise CTGeometryError("Image orientation contains invalid values.")

    if not np.all(np.isfinite(pixel_spacing)) or np.any(pixel_spacing <= 0):
        raise CTGeometryError("Pixel spacing must contain positive finite values.")

    row_direction = orientation[:3]
    column_direction = orientation[3:]

    if not np.isclose(np.linalg.norm(row_direction), 1.0, atol=1e-3):
        raise CTGeometryError("The first image orientation vector is invalid.")

    if not np.isclose(np.linalg.norm(column_direction), 1.0, atol=1e-3):
        raise CTGeometryError("The second image orientation vector is invalid.")

    if not np.isclose(
        np.dot(row_direction, column_direction),
        0.0,
        atol=1e-3,
    ):
        raise CTGeometryError("The image orientation vectors are not perpendicular.")

    series_uid = str(getattr(first, "SeriesInstanceUID", ""))

    if not series_uid:
        raise DICOMSeriesError("SeriesInstanceUID is missing.")

    for dataset in instances:
        if str(getattr(dataset, "Modality", "")).upper() != "CT":
            raise DICOMSeriesError("The series contains a non-CT instance.")

        if str(getattr(dataset, "SeriesInstanceUID", "")) != series_uid:
            raise DICOMSeriesError("Multiple DICOM series were supplied.")

        if (
            getattr(dataset, "Rows", None) != rows
            or getattr(dataset, "Columns", None) != columns
        ):
            raise CTGeometryError("CT slices have inconsistent dimensions.")

        current_orientation = getattr(
            dataset,
            "ImageOrientationPatient",
            None,
        )

        if current_orientation is None:
            raise CTGeometryError("A slice is missing ImageOrientationPatient.")

        if not np.allclose(
            np.asarray(current_orientation, dtype=np.float64),
            orientation,
            atol=1e-3,
        ):
            raise CTGeometryError("CT slices have inconsistent orientations.")

        if not getattr(dataset, "PixelData", None):
            raise DICOMSeriesError("A CT slice has no pixel data.")

        position = getattr(dataset, "ImagePositionPatient", None)

        if position is None or len(position) != 3:
            raise CTGeometryError("A CT slice is missing ImagePositionPatient.")

    return True