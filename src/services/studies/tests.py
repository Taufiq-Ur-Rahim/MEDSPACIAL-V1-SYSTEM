
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

from src.services.organizations.models import Organization
from src.services.patients.models import Patient
from src.services.doctors.models import Doctor
from src.services.technicians.models import Technician

from .models import Study
from .services import save_study, cancel_study


User = get_user_model()


class StudyServiceTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="studyowner",
            email="studyowner@example.com",
            password="test-password",
        )

        self.organization = Organization.objects.create(
            name="MedSpatial Test Clinic",
            owned_by=self.user,
        )

        self.patient = Patient.objects.create(
            organization=self.organization,
            patient_number="PAT-001",
            first_name="Test",
            last_name="Patient",
        )

        self.doctor = Doctor.objects.create(
            organization=self.organization,
            first_name="Test",
            last_name="Doctor",
            status=Doctor.Status.ACTIVE,
        )

        self.technician = Technician.objects.create(
            organization=self.organization,
            first_name="Test",
            last_name="Technician",
            modalities=["ct"],
            status=Technician.Status.ACTIVE,
        )

    def make_study(self, **overrides):
        values = {
            "organization": self.organization,
            "patient": self.patient,
            "accession_number": "MS-2026-00001",
            "modality": Study.Modality.CT,
            "study_description": "CT Chest",
            "body_region": "Chest",
            "referring_doctor": self.doctor,
            "assigned_technician": self.technician,
        }
        values.update(overrides)
        return Study(**values)

    def test_create_study_assigns_creator(self):
        study = save_study(
            study=self.make_study(),
            actor=self.user,
        )

        self.assertIsNotNone(study.pk)
        self.assertEqual(study.created_by, self.user)
        self.assertEqual(study.updated_by, self.user)
        self.assertEqual(study.accession_number, "MS-2026-00001")

    def test_accession_number_is_normalized(self):
        study = self.make_study(accession_number=" ms-2026-00002 ")

        saved = save_study(study=study, actor=self.user)

        self.assertEqual(saved.accession_number, "MS-2026-00002")

    def test_patient_must_belong_to_same_organization(self):
        another_org = Organization.objects.create(
            name="Another Clinic",
            owned_by=self.user,
        )
        another_patient = Patient.objects.create(
            organization=another_org,
            patient_number="PAT-OTHER",
            first_name="Other",
        )

        study = self.make_study(patient=another_patient)

        with self.assertRaises(ValidationError):
            save_study(study=study, actor=self.user)

    def test_doctor_must_belong_to_same_organization(self):
        another_org = Organization.objects.create(
            name="Doctor Clinic",
            owned_by=self.user,
        )
        another_doctor = Doctor.objects.create(
            organization=another_org,
            first_name="Other",
            status=Doctor.Status.ACTIVE,
        )

        study = self.make_study(referring_doctor=another_doctor)

        with self.assertRaises(ValidationError):
            save_study(study=study, actor=self.user)

    def test_technician_modality_must_match(self):
        technician = Technician.objects.create(
            organization=self.organization,
            first_name="MRI",
            modalities=["mri"],
            status=Technician.Status.ACTIVE,
        )

        study = self.make_study(assigned_technician=technician)

        with self.assertRaises(ValidationError):
            save_study(study=study, actor=self.user)

    def test_update_preserves_original_creator(self):
        study = save_study(
            study=self.make_study(),
            actor=self.user,
        )

        another_user = User.objects.create_user(
            username="anotheruser",
            email="another@example.com",
            password="test-password",
        )

        study.study_description = "Updated CT Chest"
        updated = save_study(study=study, actor=another_user)

        self.assertEqual(updated.created_by, self.user)
        self.assertEqual(updated.updated_by, another_user)

    def test_cancel_study_preserves_record(self):
        study = save_study(
            study=self.make_study(),
            actor=self.user,
        )

        cancelled = cancel_study(
            study=study,
            actor=self.user,
            reason="Patient appointment cancelled.",
        )

        self.assertEqual(cancelled.status, Study.Status.CANCELLED)
        self.assertEqual(
            cancelled.cancellation_reason,
            "Patient appointment cancelled.",
        )
        self.assertEqual(Study.objects.filter(pk=study.pk).count(), 1)

    def test_cancellation_requires_reason(self):
        study = save_study(
            study=self.make_study(),
            actor=self.user,
        )

        with self.assertRaises(ValidationError):
            cancel_study(
                study=study,
                actor=self.user,
                reason="",
            )

    def test_cancelled_study_cannot_be_updated(self):
        study = save_study(
            study=self.make_study(),
            actor=self.user,
        )
        cancel_study(
            study=study,
            actor=self.user,
            reason="Cancelled for testing.",
        )

        study.study_description = "Attempted update"

        with self.assertRaises(ValidationError):
            save_study(study=study, actor=self.user)
