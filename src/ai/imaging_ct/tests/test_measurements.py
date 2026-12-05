import numpy as np
from django.test import SimpleTestCase

from src.ai.imaging_ct.measurements.volume_metrics import (
    calculate_mask_volume_ml,
)


class CTVolumeMeasurementTests(SimpleTestCase):

    def test_calculates_volume_in_ml(self):
        # 10 voxels, each 1 mm x 1 mm x 1 mm.
        mask = np.ones((2, 2, 3), dtype=bool)

        result = calculate_mask_volume_ml(
            mask,
            spacing_xyz=(1.0, 1.0, 1.0),
        )

        self.assertEqual(result["voxel_count"], 12)
        self.assertAlmostEqual(result["volume_mm3"], 12.0)
        self.assertAlmostEqual(result["volume_ml"], 0.012)

    def test_empty_mask_has_zero_volume(self):
        mask = np.zeros((4, 4, 4), dtype=bool)

        result = calculate_mask_volume_ml(
            mask,
            spacing_xyz=(1.0, 1.0, 1.0),
        )

        self.assertEqual(result["voxel_count"], 0)
        self.assertEqual(result["volume_ml"], 0.0)

    def test_non_unit_spacing_is_used(self):
        mask = np.ones((2, 2, 2), dtype=bool)

        result = calculate_mask_volume_ml(
            mask,
            spacing_xyz=(2.0, 2.0, 2.0),
        )

        # 8 voxels x 8 mm³ = 64 mm³ = 0.064 mL.
        self.assertAlmostEqual(result["volume_mm3"], 64.0)
        self.assertAlmostEqual(result["volume_ml"], 0.064)

    def test_invalid_spacing_is_rejected(self):
        mask = np.ones((2, 2, 2), dtype=bool)

        with self.assertRaises(ValueError):
            calculate_mask_volume_ml(
                mask,
                spacing_xyz=(1.0, 0.0, 1.0),
            )