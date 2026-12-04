
from django.test import SimpleTestCase

from .contracts import PipelineContext, PipelineResult
from .evaluation.metrics import (
    absolute_volume_error,
    dice_coefficient,
    intersection_over_union,
    relative_volume_error,
)
from .exceptions import (
    PipelineAlreadyRegistered,
    PipelineNotFound,
)
from .pipelines.base import BasePipeline
from .pipelines.registry import PipelineRegistry


class EvaluationMetricTests(SimpleTestCase):

    def test_dice_identical_masks(self):
        mask = [1, 1, 0, 0, 1]

        self.assertEqual(
            dice_coefficient(mask, mask),
            1.0,
        )

    def test_dice_disjoint_masks(self):
        reference = [1, 1, 0, 0]
        prediction = [0, 0, 1, 1]

        self.assertEqual(
            dice_coefficient(reference, prediction),
            0.0,
        )

    def test_iou_identical_masks(self):
        mask = [1, 0, 1, 0]

        self.assertEqual(
            intersection_over_union(mask, mask),
            1.0,
        )

    def test_empty_masks(self):
        self.assertEqual(
            dice_coefficient([], []),
            1.0,
        )

        self.assertEqual(
            intersection_over_union([], []),
            1.0,
        )

    def test_mask_length_mismatch(self):
        with self.assertRaises(ValueError):
            dice_coefficient([1, 0], [1])

    def test_absolute_volume_error(self):
        self.assertEqual(
            absolute_volume_error(100, 115),
            15,
        )

    def test_relative_volume_error(self):
        self.assertAlmostEqual(
            relative_volume_error(100, 115),
            0.15,
        )

    def test_relative_volume_error_zero_reference(self):
        self.assertIsNone(
            relative_volume_error(0, 10),
        )


class FakePipeline(BasePipeline):
    key = "test_pipeline"
    supported_modalities = ("ct",)
    task_type = "segmentation"

    def run(self, context: PipelineContext):
        return PipelineResult(summary={"status": "test"})


class PipelineRegistryTests(SimpleTestCase):

    def setUp(self):
        self.registry = PipelineRegistry()
        self.pipeline = FakePipeline()

    def test_register_pipeline(self):
        self.registry.register(self.pipeline)

        self.assertIn(
            "test_pipeline",
            self.registry.keys(),
        )

    def test_get_registered_pipeline(self):
        self.registry.register(self.pipeline)

        self.assertIs(
            self.registry.get("test_pipeline"),
            self.pipeline,
        )

    def test_duplicate_registration_is_rejected(self):
        self.registry.register(self.pipeline)

        with self.assertRaises(PipelineAlreadyRegistered):
            self.registry.register(self.pipeline)

    def test_unknown_pipeline_is_rejected(self):
        with self.assertRaises(PipelineNotFound):
            self.registry.get("missing_pipeline")

    def test_unregister_pipeline(self):
        self.registry.register(self.pipeline)
        self.registry.unregister("test_pipeline")

        self.assertEqual(
            self.registry.keys(),
            (),
        )
