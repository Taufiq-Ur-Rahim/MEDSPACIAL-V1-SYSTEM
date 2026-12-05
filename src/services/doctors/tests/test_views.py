from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from src.services.organizations.models import Organization
from src.services.doctors.models import Doctor

User = get_user_model()


class DoctorViewTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            username="owner", email="owner@example.com", password="StrongPass123!"
        )
        self.org = Organization.objects.create(name="View Clinic", owned_by=self.owner)
        self.client.force_login(self.owner)

    def test_doctor_list_requires_login(self):
        self.client.logout()
        response = self.client.get(reverse("doctors:doctor_list"))
        self.assertEqual(response.status_code, 302)

    def test_owner_can_view_doctor_list(self):
        response = self.client.get(reverse("doctors:doctor_list"))
        self.assertEqual(response.status_code, 200)

    def test_owner_can_create_doctor(self):
        response = self.client.post(reverse("doctors:doctor_create"), {
            "organizations": self.org.pk,
            "first_name": "Hassan",
            "last_name": "Ali",
            "email": "hassan@example.com",
            "registration_number": "PMDC-901",
            "specialization": "Radiology",
            "qualification": "MBBS, FCPS",
            "department": "Radiology",
            "designation": "Consultant",
            "years_of_experience": 8,
            "status": "active",
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Doctor.objects.filter(first_name="Hassan").exists())
