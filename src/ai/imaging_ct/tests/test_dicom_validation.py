from types import SimpleNamespace

import numpy as np
from django.test import SimpleTestCase

from src.ai.imaging_ct.exceptions import (
    CTGeometryError,
    DICOMSeriesError,
)
from src.ai.imaging_ct.preprocessing.validation import (
    validate_ct_series,
)


def make_dataset(**overrides):
    values = {
        "Modality": "CT",
        "SeriesInstanceUID": "1.2.3.4",
        "Rows": 64,
        "Columns": 64,
        "ImageOrientationPatient": [
            1.0, 0.0, 0.0,
            0.0, 1.0, 0.0,
        ],
        "PixelSpacing": [0.7, 0.7],
        "ImagePositionPatient": [0.0, 0.0, 0.0],
        "PixelData": b"pixel-data",
    }

    values.update(overrides)

    return SimpleNamespace(**values)


class CTDICOMValidationTests(SimpleTestCase):

    def test_valid_ct_slice_passes(self):
        self.assertTrue(
            validate_ct_series([make_dataset()])
        )

    def test_empty_series_is_rejected(self):
        with self.assertRaises(DICOMSeriesError):
            validate_ct_series([])

    def test_non_ct_modality_is_rejected(self):
        with self.assertRaises(DICOMSeriesError):
            validate_ct_series([
                make_dataset(Modality="MR")
            ])

    def test_inconsistent_dimensions_are_rejected(self):
        with self.assertRaises(CTGeometryError):
            validate_ct_series([
                make_dataset(),
                make_dataset(Rows=128),
            ])

    def test_inconsistent_orientation_is_rejected(self):
        with self.assertRaises(CTGeometryError):
            validate_ct_series([
                make_dataset(),
                make_dataset(
                    ImageOrientationPatient=[
                        0.0, 1.0, 0.0,
                        1.0, 0.0, 0.0,
                    ]
                ),
            ])

    def test_invalid_pixel_spacing_is_rejected(self):
        with self.assertRaises(CTGeometryError):
            validate_ct_series([
                make_dataset(PixelSpacing=[0.0, 0.7])
            ])