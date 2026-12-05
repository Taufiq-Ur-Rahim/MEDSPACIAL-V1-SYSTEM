from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from src.services.organizations.models import Organization
from src.services.technicians.models import Technician

User = get_user_model()


class TechnicianViewTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            username="owner", email="owner@example.com", password="StrongPass123!"
        )
        self.org = Organization.objects.create(name="Technician View Clinic", owned_by=self.owner)
        self.client.force_login(self.owner)

    def test_list_requires_login(self):
        self.client.logout()
        self.assertEqual(
            self.client.get(reverse("technicians:technician_list")).status_code, 302
        )

    def test_owner_can_view_list(self):
        self.assertEqual(
            self.client.get(reverse("technicians:technician_list")).status_code, 200
        )

    def test_owner_can_create_technician(self):
        response = self.client.post(reverse("technicians:technician_create"), {
            "organizations": self.org.pk,
            "first_name": "Usman",
            "last_name": "Raza",
            "employee_id": "IMG-12",
            "qualification": "BS Medical Imaging Technology",
            "certification": "CT Certification",
            "department": "Radiology",
            "designation": "CT Technologist",
            "years_of_experience": 4,
            "modalities": ["ct", "xray"],
            "status": "active",
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Technician.objects.filter(employee_id="IMG-12").exists())
