from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase

from src.services.organizations.models import Organization
from src.services.technicians.models import Technician

User = get_user_model()


class TechnicianModelTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            username="owner", email="owner@example.com", password="StrongPass123!"
        )
        self.organization = Organization.objects.create(
            name="Imaging Test Center", owned_by=self.owner
        )

    def test_technician_name_and_modalities(self):
        technician = Technician.objects.create(
            organization=self.organization,
            first_name="Bilal",
            last_name="Ahmed",
            modalities=["ct", "mri"],
        )
        self.assertEqual(technician.full_name, "Bilal Ahmed")
        self.assertIn("ct", technician.modalities)

    def test_employee_id_unique_inside_organization(self):
        Technician.objects.create(
            organization=self.organization, first_name="One", employee_id="TECH-1"
        )
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Technician.objects.create(
                    organization=self.organization, first_name="Two", employee_id="TECH-1"
                )

    def test_invalid_modality_fails_validation(self):
        technician = Technician(
            organization=self.organization, first_name="Test",
            modalities=["not-a-modality"],
        )
        from django.core.exceptions import ValidationError
        with self.assertRaises(ValidationError):
            technician.full_clean()
