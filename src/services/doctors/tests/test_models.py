from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase

from src.services.organizations.models import Organization
from src.services.doctors.models import Doctor

User = get_user_model()


class DoctorModelTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            username="owner", email="owner@example.com", password="StrongPass123!"
        )
        self.organization = Organization.objects.create(
            name="MedSpatial Test Clinic", owned_by=self.owner
        )

    def test_doctor_string_and_full_name(self):
        doctor = Doctor.objects.create(
            organization=self.organization, first_name="Ayesha", last_name="Khan"
        )
        self.assertEqual(doctor.full_name, "Ayesha Khan")
        self.assertEqual(str(doctor), "Ayesha Khan")

    def test_registration_number_unique_inside_organization(self):
        Doctor.objects.create(
            organization=self.organization, first_name="One",
            registration_number="PMDC-123",
        )
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Doctor.objects.create(
                    organization=self.organization, first_name="Two",
                    registration_number="PMDC-123",
                )

    def test_same_registration_can_exist_in_different_organizations(self):
        other = Organization.objects.create(name="Other Clinic", owned_by=self.owner)
        Doctor.objects.create(
            organization=self.organization, first_name="One",
            registration_number="REG-55",
        )
        second = Doctor.objects.create(
            organization=other, first_name="Two",
            registration_number="REG-55",
        )
        self.assertIsNotNone(second.pk)
