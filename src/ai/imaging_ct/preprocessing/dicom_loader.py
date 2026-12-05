import numpy as np
import pydicom

from src.services.imaging.models import ImagingInstance

from src.ai.imaging_ct.exceptions import (
    CTGeometryError,
    DICOMSeriesError,
)

from .hu_conversion import convert_series_to_hu
from .validation import validate_ct_series


def load_dicom_datasets(series):
    """
    Load original private DICOM files associated with an ImagingSeries.

    ImagingInstance uses the `series` foreign key and `file` field
    in the existing Imaging service.
    """
    instances = (
        ImagingInstance.objects
        .filter(
            series=series,
            organization_id=series.organization_id,
        )
        .order_by("instance_number", "created_at")
    )

    if not instances.exists():
        raise DICOMSeriesError("No DICOM instances are available for this series.")

    datasets = []

    for instance in instances:
        try:
            with instance.file.open("rb") as dicom_file:
                dataset = pydicom.dcmread(
                    dicom_file,
                    force=False,
                )

            datasets.append(dataset)

        except Exception as exc:
            raise DICOMSeriesError(
                f"Could not read a stored DICOM instance: {exc}"
            ) from exc

    validate_ct_series(datasets)

    return datasets


def sort_slices_by_position(datasets):
    """
    Sort slices using the physical position projected onto the
    slice normal, not InstanceNumber.

    This is important because InstanceNumber is not guaranteed
    to reflect physical slice order.
    """
    first = datasets[0]

    orientation = np.asarray(
        first.ImageOrientationPatient,
        dtype=np.float64,
    )

    row_direction = orientation[:3]
    column_direction = orientation[3:]

    normal = np.cross(row_direction, column_direction)
    normal = normal / np.linalg.norm(normal)

    positioned = []

    for dataset in datasets:
        position = np.asarray(
            dataset.ImagePositionPatient,
            dtype=np.float64,
        )

        projected_position = float(np.dot(position, normal))

        positioned.append((projected_position, dataset))

    positioned.sort(key=lambda item: item[0])

    ordered_positions = [item[0] for item in positioned]

    if len(ordered_positions) > 1:
        differences = np.diff(ordered_positions)

        if np.any(differences <= 0):
            raise CTGeometryError(
                "The series contains duplicate or invalid slice positions."
            )

        median_spacing = float(np.median(differences))

        if median_spacing <= 0:
            raise CTGeometryError("Invalid distance between CT slices.")

        # Do not silently accept missing slices or irregular spacing.
        if not np.allclose(
            differences,
            median_spacing,
            rtol=0.05,
            atol=0.05,
        ):
            raise CTGeometryError(
                "The CT series has irregular slice spacing. "
                "Resampling must be performed explicitly before segmentation."
            )

    return [item[1] for item in positioned]


def load_ct_volume(series):
    """
    Return a dictionary containing the calibrated CT volume,
    ordered DICOM datasets, and physical geometry.
    """
    datasets = load_dicom_datasets(series)
    ordered = sort_slices_by_position(datasets)

    volume_hu = convert_series_to_hu(ordered)

    first = ordered[0]

    orientation = np.asarray(
        first.ImageOrientationPatient,
        dtype=np.float64,
    )

    row_direction = orientation[:3]
    column_direction = orientation[3:]

    normal = np.cross(row_direction, column_direction)
    normal = normal / np.linalg.norm(normal)

    pixel_spacing = np.asarray(
        first.PixelSpacing,
        dtype=np.float64,
    )

    if len(ordered) > 1:
        positions = np.asarray(
            [
                np.asarray(item.ImagePositionPatient, dtype=np.float64)
                for item in ordered
            ]
        )

        slice_spacing = float(
            np.median(
                np.diff(positions @ normal)
            )
        )
    else:
        slice_spacing = float(
            getattr(
                first,
                "SpacingBetweenSlices",
                getattr(first, "SliceThickness", 1.0),
            )
        )

    if slice_spacing <= 0:
        raise CTGeometryError("Slice spacing must be positive.")

    return {
        "volume_hu": volume_hu,
        "datasets": ordered,
        "origin": tuple(
            float(value)
            for value in first.ImagePositionPatient
        ),
        "spacing": (
            float(pixel_spacing[1]),
            float(pixel_spacing[0]),
            float(slice_spacing),
        ),
        "direction": (
            float(row_direction[0]),
            float(column_direction[0]),
            float(normal[0]),
            float(row_direction[1]),
            float(column_direction[1]),
            float(normal[1]),
            float(row_direction[2]),
            float(column_direction[2]),
            float(normal[2]),
        ),
        "slice_count": len(ordered),
        "rows": int(first.Rows),
        "columns": int(first.Columns),
    }