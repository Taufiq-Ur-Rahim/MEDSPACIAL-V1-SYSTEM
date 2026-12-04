from django.contrib.auth import get_user_model
from django.test import TestCase

from src.services.organizations.models import Organization
from src.services.doctors.models import Doctor
from src.services.doctors.services import save_doctor, deactivate_doctor

User = get_user_model()


class DoctorServiceTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="doctoradmin", email="admin@example.com", password="StrongPass123!"
        )
        self.org = Organization.objects.create(name="Service Clinic", owned_by=self.user)

    def test_save_service_sets_creator_and_persists(self):
        doctor = Doctor(organization=self.org, first_name="Sara")
        saved = save_doctor(doctor=doctor, actor=self.user)
        self.assertEqual(saved.created_by, self.user)
        self.assertTrue(Doctor.objects.filter(pk=saved.pk).exists())

    def test_deactivate_service_preserves_record(self):
        doctor = Doctor.objects.create(organization=self.org, first_name="Sara")
        deactivate_doctor(doctor=doctor)
        doctor.refresh_from_db()
        self.assertEqual(doctor.status, Doctor.Status.INACTIVE)
