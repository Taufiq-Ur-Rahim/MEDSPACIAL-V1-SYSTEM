from django.test import TestCase

from src.services.organizations.models import Organization
from src.services.users.models import User

from .forms import PatientForm
from .models import Patient
from .services import save_patient, deactivate_patient


class PatientServiceTests(TestCase):

    def setUp(self):
        self.owner = User.objects.create_user(
            username="patient_owner",
            email="owner@example.com",
            password="TestPassword123!",
        )

        self.organization = Organization.objects.create(
            name="Test Medical Center",
            owned_by=self.owner,
        )

    def build_patient(self, **overrides):
        data = {
            "organization": self.organization,
            "patient_number": "PAT-001",
            "first_name": "John",
            "last_name": "Doe",
        }
        data.update(overrides)
        return Patient(**data)

    def test_create_patient_assigns_created_by(self):
        patient = save_patient(
            patient=self.build_patient(),
            actor=self.owner,
        )

        self.assertIsNotNone(patient.pk)
        self.assertEqual(patient.created_by, self.owner)
        self.assertEqual(patient.patient_number, "PAT-001")

    def test_patient_number_is_normalized(self):
        patient = self.build_patient(patient_number=" pat-002 ")

        save_patient(
            patient=patient,
            actor=self.owner,
        )

        self.assertEqual(patient.patient_number, "PAT-002")

    def test_patient_number_must_be_unique_per_organization(self):
        save_patient(
            patient=self.build_patient(),
            actor=self.owner,
        )

        duplicate = self.build_patient(
            patient_number="PAT-001",
            first_name="Jane",
        )

        with self.assertRaises(Exception):
            save_patient(
                patient=duplicate,
                actor=self.owner,
            )

    def test_update_preserves_original_created_by(self):
        patient = save_patient(
            patient=self.build_patient(),
            actor=self.owner,
        )

        another_user = User.objects.create_user(
            username="another_user",
            email="another@example.com",
            password="TestPassword123!",
        )

        original_creator = patient.created_by
        patient.first_name = "Updated"

        save_patient(
            patient=patient,
            actor=another_user,
        )

        patient.refresh_from_db()

        self.assertEqual(patient.first_name, "Updated")
        self.assertEqual(patient.created_by, original_creator)

    def test_deactivate_patient_preserves_record(self):
        patient = save_patient(
            patient=self.build_patient(),
            actor=self.owner,
        )

        patient_id = patient.pk

        deactivate_patient(patient=patient)

        self.assertTrue(
            Patient.objects.filter(
                pk=patient_id,
                status=Patient.Status.INACTIVE,
            ).exists()
        )

    def test_form_rejects_duplicate_patient_number(self):
        save_patient(
            patient=self.build_patient(),
            actor=self.owner,
        )

        form = PatientForm(
            data={
                "organization": self.organization.pk,
                "patient_number": "PAT-001",
                "first_name": "Jane",
                "last_name": "Doe",
                "gender": Patient.Gender.UNDISCLOSED,
                "blood_group": Patient.BloodGroup.UNKNOWN,
                "status": Patient.Status.ACTIVE,
            },
            actor=self.owner,
            accessible_organizations=Organization.objects.filter(
                pk=self.organization.pk,
            ),
        )

        self.assertFalse(form.is_valid())
        self.assertIn("patient_number", form.errors)

    def test_form_rejects_organization_outside_accessible_queryset(self):
        other_owner = User.objects.create_user(
            username="other_owner",
            email="other@example.com",
            password="TestPassword123!",
        )

        other_organization = Organization.objects.create(
            name="Other Medical Center",
            owned_by=other_owner,
        )

        form = PatientForm(
            data={
                "organization": other_organization.pk,
                "patient_number": "PAT-OTHER",
                "first_name": "Jane",
                "gender": Patient.Gender.UNDISCLOSED,
                "blood_group": Patient.BloodGroup.UNKNOWN,
                "status": Patient.Status.ACTIVE,
            },
            actor=self.owner,
            accessible_organizations=Organization.objects.filter(
                pk=self.organization.pk,
            ),
        )

        self.assertFalse(form.is_valid())
        self.assertIn("organization", form.errors)