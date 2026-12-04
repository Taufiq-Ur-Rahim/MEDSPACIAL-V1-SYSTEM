from django.contrib.auth import get_user_model
from django.test import TestCase

from src.services.organizations.models import Organization
from src.services.technicians.models import Technician
from src.services.technicians.services import save_technician, deactivate_technician

User = get_user_model()


class TechnicianServiceTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="techadmin", email="admin@example.com", password="StrongPass123!"
        )
        self.org = Organization.objects.create(name="Technician Clinic", owned_by=self.user)

    def test_save_sets_creator(self):
        technician = Technician(organization=self.org, first_name="Ali")
        saved = save_technician(technician=technician, actor=self.user)
        self.assertEqual(saved.created_by, self.user)

    def test_deactivate_preserves_profile(self):
        technician = Technician.objects.create(organization=self.org, first_name="Ali")
        deactivate_technician(technician=technician)
        technician.refresh_from_db()
        self.assertEqual(technician.status, Technician.Status.INACTIVE)
