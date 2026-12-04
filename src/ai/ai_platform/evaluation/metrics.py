
from itertools import zip_longest


def _binary_counts(reference, prediction):
    """Count binary-mask intersection and foreground voxels."""

    sentinel = object()

    intersection = 0
    reference_count = 0
    prediction_count = 0

    for ref_value, pred_value in zip_longest(
        reference,
        prediction,
        fillvalue=sentinel,
    ):
        if ref_value is sentinel or pred_value is sentinel:
            raise ValueError(
                "Reference and prediction masks must have equal lengths."
            )

        ref = bool(ref_value)
        pred = bool(pred_value)

        if ref:
            reference_count += 1

        if pred:
            prediction_count += 1

        if ref and pred:
            intersection += 1

    return intersection, reference_count, prediction_count


def dice_coefficient(reference, prediction):
    """Calculate binary Dice similarity."""

    intersection, ref_count, pred_count = _binary_counts(
        reference,
        prediction,
    )

    denominator = ref_count + pred_count

    if denominator == 0:
        return 1.0

    return (2.0 * intersection) / denominator


def intersection_over_union(reference, prediction):
    """Calculate binary intersection over union."""

    intersection, ref_count, pred_count = _binary_counts(
        reference,
        prediction,
    )

    union = ref_count + pred_count - intersection

    if union == 0:
        return 1.0

    return intersection / union


def absolute_volume_error(reference_volume, predicted_volume):
    """Calculate absolute difference between two measured volumes."""

    if reference_volume < 0 or predicted_volume < 0:
        raise ValueError("Volumes cannot be negative.")

    return abs(predicted_volume - reference_volume)


def relative_volume_error(reference_volume, predicted_volume):
    """
    Calculate relative volume error.

    Returns None when the reference volume is zero and the
    relative error is undefined.
    """

    if reference_volume < 0 or predicted_volume < 0:
        raise ValueError("Volumes cannot be negative.")

    if reference_volume == 0:
        return 0.0 if predicted_volume == 0 else None

    return (
        abs(predicted_volume - reference_volume)
        / reference_volume
    )
