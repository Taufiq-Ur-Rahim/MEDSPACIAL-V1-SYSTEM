
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from src.services.organizations.models import (
    Organization,
    OrganizationMember,
)

from .models import AuditEvent
from .services import record_event, sanitize_data


User = get_user_model()


class AuditEventTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="audit-owner",
            email="audit@example.com",
            password="TestPassword123!",
        )

        self.organization = Organization.objects.create(
            name="Audit Test Organization",
            owned_by=self.user,
        )

    def make_event(self, **kwargs):
        defaults = {
            "organization": self.organization,
            "actor": self.user,
            "action": AuditEvent.Action.CREATE,
            "event_type": "patients.patient.created",
            "description": "Patient record created.",
        }

        defaults.update(kwargs)

        return AuditEvent.objects.create(**defaults)

    def test_create_audit_event(self):
        event = self.make_event()

        self.assertIsNotNone(event.event_id)
        self.assertEqual(event.organization, self.organization)
        self.assertEqual(event.actor, self.user)
        self.assertEqual(
            event.action,
            AuditEvent.Action.CREATE,
        )

    def test_event_is_immutable(self):
        event = self.make_event()

        event.description = "Modified description."

        with self.assertRaises(ValidationError):
            event.save()

        event.refresh_from_db()

        self.assertEqual(
            event.description,
            "Patient record created.",
        )

    def test_queryset_update_is_blocked(self):
        event = self.make_event()

        with self.assertRaises(ValidationError):
            AuditEvent.objects.filter(pk=event.pk).update(
                description="Modified"
            )

    def test_queryset_delete_is_blocked(self):
        event = self.make_event()

        with self.assertRaises(ValidationError):
            AuditEvent.objects.filter(pk=event.pk).delete()

        self.assertTrue(
            AuditEvent.objects.filter(pk=event.pk).exists()
        )

    def test_instance_delete_is_blocked(self):
        event = self.make_event()

        with self.assertRaises(ValidationError):
            event.delete()

        self.assertTrue(
            AuditEvent.objects.filter(pk=event.pk).exists()
        )

    def test_actor_must_belong_to_organization(self):
        other_user = User.objects.create_user(
            username="unrelated-user",
            email="unrelated@example.com",
            password="TestPassword123!",
        )

        with self.assertRaises(ValidationError):
            self.make_event(actor=other_user)

    def test_organization_can_be_null_for_platform_events(self):
        event = record_event(
            event_type="platform.system.maintenance",
            action=AuditEvent.Action.OTHER,
            description="Platform maintenance recorded.",
            actor=self.user,
        )

        self.assertIsNone(event.organization)

    def test_sensitive_data_is_redacted(self):
        data = {
            "username": "test-user",
            "password": "secret123",
            "access_token": "token123",
            "profile": {
                "api_key": "private-key",
                "name": "Test",
            },
        }

        sanitized = sanitize_data(data)

        self.assertEqual(sanitized["username"], "test-user")
        self.assertEqual(sanitized["password"], "[REDACTED]")
        self.assertEqual(
            sanitized["access_token"],
            "[REDACTED]",
        )
        self.assertEqual(
            sanitized["profile"]["api_key"],
            "[REDACTED]",
        )

    def test_record_event_service(self):
        event = record_event(
            event_type="reports.report.finalized",
            action=AuditEvent.Action.FINALIZE,
            description="Clinical report finalized.",
            actor=self.user,
            organization=self.organization,
            metadata={"source": "reports"},
            changes={"status": "final"},
        )

        self.assertEqual(
            event.event_type,
            "reports.report.finalized",
        )
        self.assertEqual(event.metadata["source"], "reports")
        self.assertEqual(event.changes["status"], "final")


class AuditAccessTests(TestCase):

    def setUp(self):
        self.owner = User.objects.create_user(
            username="audit-access-owner",
            email="owner@example.com",
            password="TestPassword123!",
        )

        self.member = User.objects.create_user(
            username="audit-access-member",
            email="member@example.com",
            password="TestPassword123!",
        )

        self.outsider = User.objects.create_user(
            username="audit-outsider",
            email="outsider@example.com",
            password="TestPassword123!",
        )

        self.organization = Organization.objects.create(
            name="Organization One",
            owned_by=self.owner,
        )

        self.member_two = Organization.objects.create(
            name="Organization Two",
            owned_by=self.outsider,
        )

        OrganizationMember.objects.create(
            organization=self.organization,
            user=self.member,
            role=OrganizationMember.Role.MEMBER,
            permissions={"view_audit_logs": True},
        )

        self.event_one = AuditEvent.objects.create(
            organization=self.organization,
            actor=self.owner,
            action=AuditEvent.Action.CREATE,
            event_type="patients.patient.created",
            description="First organization event.",
        )

        self.event_two = AuditEvent.objects.create(
            organization=self.member_two,
            actor=self.outsider,
            action=AuditEvent.Action.CREATE,
            event_type="patients.patient.created",
            description="Second organization event.",
        )

    def test_owner_can_view_audit_history(self):
        self.client.force_login(self.owner)

        response = self.client.get(
            reverse("audit:audit_list")
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "First organization event.")
        self.assertNotContains(response, "Second organization event.")

    def test_authorized_member_can_view_audit_history(self):
        self.client.force_login(self.member)

        response = self.client.get(
            reverse("audit:audit_list")
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "First organization event.")

    def test_member_without_permission_cannot_view_events(self):
        OrganizationMember.objects.filter(
            organization=self.organization,
            user=self.member,
        ).update(permissions={})

        self.client.force_login(self.member)

        response = self.client.get(
            reverse("audit:audit_list")
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "First organization event.")

    def test_outsider_cannot_view_another_organization_event(self):
        self.client.force_login(self.member)

        response = self.client.get(
            reverse(
                "audit:audit_detail",
                kwargs={"pk": self.event_two.pk},
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_owner_can_view_event_detail(self):
        self.client.force_login(self.owner)

        response = self.client.get(
            reverse(
                "audit:audit_detail",
                kwargs={"pk": self.event_one.pk},
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "First organization event.")

    def test_anonymous_user_is_redirected(self):
        response = self.client.get(
            reverse("audit:audit_list")
        )

        self.assertEqual(response.status_code, 302)
