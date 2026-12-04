from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

from src.services.organizations.models import Organization
from src.services.patients.models import Patient
from src.services.studies.models import Study

from .models import Report, ReportAddendum
from .services import (
    add_report_addendum,
    finalize_report,
    save_report_draft,
)


User = get_user_model()


class ReportWorkflowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="report-author",
            email="author@example.com",
            password="TestPassword123!",
        )

        self.organization = Organization.objects.create(
            name="Test Imaging Center",
            owned_by=self.user,
        )

        self.patient = Patient.objects.create(
            organization=self.organization,
            patient_number="PAT-001",
            first_name="Test",
            last_name="Patient",
        )

        self.study = Study.objects.create(
            organization=self.organization,
            patient=self.patient,
            accession_number="ST-2026-001",
            modality=Study.Modality.CT,
            study_description="CT Head",
            status=Study.Status.COMPLETED,
        )

    def make_report(self):
        return Report(
            study=self.study,
            findings="No acute abnormality identified.",
            impression="No acute intracranial finding.",
        )

    def test_create_report_draft(self):
        report = save_report_draft(
            report=self.make_report(),
            actor=self.user,
        )

        self.assertEqual(report.status, Report.Status.DRAFT)
        self.assertEqual(report.organization, self.organization)
        self.assertEqual(report.report_number, "RPT-ST-2026-001")
        self.assertEqual(report.created_by, self.user)
        self.assertTrue(Report.objects.filter(study=self.study).exists())

    def test_only_one_report_can_exist_per_study(self):
        save_report_draft(
            report=self.make_report(),
            actor=self.user,
        )

        with self.assertRaises(ValidationError):
            save_report_draft(
                report=self.make_report(),
                actor=self.user,
            )

    def test_finalization_requires_completed_study(self):
        self.study.status = Study.Status.IN_PROGRESS
        self.study.save(update_fields=["status"])

        report = save_report_draft(
            report=self.make_report(),
            actor=self.user,
        )

        with self.assertRaises(ValidationError):
            finalize_report(report=report, actor=self.user)

        report.refresh_from_db()
        self.assertEqual(report.status, Report.Status.DRAFT)

    def test_finalization_locks_report(self):
        report = save_report_draft(
            report=self.make_report(),
            actor=self.user,
        )

        finalized = finalize_report(
            report=report,
            actor=self.user,
        )

        self.assertEqual(finalized.status, Report.Status.FINAL)
        self.assertEqual(finalized.finalized_by, self.user)
        self.assertIsNotNone(finalized.finalized_at)

        finalized.findings = "Attempted modification."

        with self.assertRaises(ValidationError):
            save_report_draft(
                report=finalized,
                actor=self.user,
            )

        finalized.refresh_from_db()
        self.assertEqual(
            finalized.findings,
            "No acute abnormality identified.",
        )

    def test_addendum_can_be_added_to_final_report(self):
        report = save_report_draft(
            report=self.make_report(),
            actor=self.user,
        )
        finalize_report(report=report, actor=self.user)

        addendum = add_report_addendum(
            report=report,
            actor=self.user,
            content="Supplementary note for testing.",
        )

        self.assertEqual(addendum.report_id, report.pk)
        self.assertEqual(addendum.created_by, self.user)
        self.assertEqual(ReportAddendum.objects.count(), 1)

    def test_addendum_is_rejected_for_draft(self):
        report = save_report_draft(
            report=self.make_report(),
            actor=self.user,
        )

        with self.assertRaises(ValidationError):
            add_report_addendum(
                report=report,
                actor=self.user,
                content="This should not be accepted.",
            )

        self.assertEqual(ReportAddendum.objects.count(), 0)

    def test_cancelled_study_cannot_receive_report(self):
        self.study.status = Study.Status.CANCELLED
        self.study.save(update_fields=["status"])

        with self.assertRaises(ValidationError):
            save_report_draft(
                report=self.make_report(),
                actor=self.user,
            )