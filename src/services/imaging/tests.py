from django.test import SimpleTestCase
from django.core.exceptions import ValidationError

from src.services.studies.models import Study

from .services import (
    DICOM_MODALITY_MAP,
    _float_list,
    _float_value,
    _int_value,
    _validate_modality,
)


class ImagingUtilityTests(SimpleTestCase):

    def test_ct_modality_mapping(self):
        self.assertEqual(DICOM_MODALITY_MAP["CT"], "ct")

    def test_mri_modality_mapping(self):
        self.assertEqual(DICOM_MODALITY_MAP["MR"], "mri")

    def test_xray_modality_mapping(self):
        self.assertEqual(DICOM_MODALITY_MAP["DX"], "xray")
        self.assertEqual(DICOM_MODALITY_MAP["CR"], "xray")

    def test_float_list_conversion(self):
        self.assertEqual(
            _float_list(["0.5", "0.7"]),
            [0.5, 0.7],
        )

    def test_invalid_float_list(self):
        self.assertIsNone(_float_list(["invalid"]))

    def test_numeric_conversion(self):
        self.assertEqual(_float_value("1.25"), 1.25)
        self.assertEqual(_int_value("512"), 512)

    def test_invalid_modality_is_rejected(self):
        study = Study(modality=Study.Modality.CT)

        with self.assertRaises(ValidationError):
            _validate_modality(study, "UNKNOWN")

    def test_mri_does_not_match_ct_study(self):
        study = Study(modality=Study.Modality.CT)

        with self.assertRaises(ValidationError):
            _validate_modality(study, "MR")

    def test_other_study_accepts_supported_modality(self):
        study = Study(modality=Study.Modality.OTHER)

        _validate_modality(study, "CT")