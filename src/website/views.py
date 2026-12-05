from datetime import timedelta

from django.db.models import Count, F
from django.utils import timezone
from django.views.generic import TemplateView

from src.services.users.models import User
from src.services.organizations.models import Organization
from src.services.doctors.models import Doctor
from src.services.doctors.filters import DoctorFilter
from src.services.technicians.models import Technician
from src.services.patients.models import Patient
from src.services.studies.models import Study
from src.services.imaging.models import ImagingSeries, ImagingInstance
from src.services.reports.models import Report, ReportAddendum
from src.services.audit.models import AuditEvent

from src.ai.ai_platform.models import (
    AIModel,
    AIModelVersion,
    ModelEvaluation,
    ProcessingJob,
    ProcessingArtifact,
)



class HomePageView(TemplateView):
    template_name = "website/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        now = timezone.now()
        last_7_days = now - timedelta(days=7)
        last_30_days = now - timedelta(days=30)

        # =====================================================
        # BASE QUERYSETS
        # =====================================================

        organizations_qs = Organization.objects.all()
        doctors_qs = Doctor.objects.all()
        technicians_qs = Technician.objects.all()
        patients_qs = Patient.objects.all()
        studies_qs = Study.objects.all()
        series_qs = ImagingSeries.objects.all()
        instances_qs = ImagingInstance.objects.all()
        reports_qs = Report.objects.all()
        audit_qs = AuditEvent.objects.all()
        ai_models_qs = AIModel.objects.all()
        ai_versions_qs = AIModelVersion.objects.all()
        ai_jobs_qs = ProcessingJob.objects.all()
        ai_artifacts_qs = ProcessingArtifact.objects.all()

        # =====================================================
        # DOCTOR DISCOVERY
        # =====================================================

        base_qs = (
            doctors_qs
            .filter(status=Doctor.Status.ACTIVE)
            .select_related("user", "organization")
        )

        context["doctor_filter"] = DoctorFilter(
            self.request.GET or None,
            queryset=base_qs,
        )

        # Top doctors based on professional experience.
        context["top_doctors"] = list(
            base_qs
            .order_by(
                F("years_of_experience").desc(nulls_last=True),
                "-id",
            )[:8]
        )

        # Total doctors and professional experience.
        context["doctors_by_experience"] = (
            doctors_qs
            .values("years_of_experience")
            .annotate(total=Count("id"))
            .order_by("-years_of_experience")
        )

        # =====================================================
        # FEATURED ORGANIZATIONS
        # =====================================================

        context["featured_orgs"] = list(
            organizations_qs
            .filter(is_active=True)
            .select_related("country", "state", "city", "owned_by")
            .annotate(
                doctors_count=Count("doctors", distinct=True),
                technicians_count=Count("technicians", distinct=True),
                patients_count=Count("patients", distinct=True),
                studies_count=Count("imaging_studies", distinct=True),
            )
            .order_by("-created_on")[:8]
        )

        # Organization registration and verification overview.
        context["organizations_by_verification"] = (
            organizations_qs
            .values("verification_status")
            .annotate(total=Count("id"))
            .order_by("-total")
        )

        context["organizations_by_activity"] = {
            "active": organizations_qs.filter(is_active=True).count(),
            "inactive": organizations_qs.filter(is_active=False).count(),
            "completed": organizations_qs.filter(is_completed=True).count(),
            "incomplete": organizations_qs.filter(is_completed=False).count(),
        }

        # =====================================================
        # SPECIALIZATIONS
        # =====================================================

        context["specialities_top"] = list(
            doctors_qs
            .filter(status=Doctor.Status.ACTIVE)
            .exclude(specialization__isnull=True)
            .exclude(specialization__exact="")
            .values("specialization")
            .annotate(total=Count("id"))
            .order_by("-total")[:8]
        )

        # Doctor departments.
        context["departments_top"] = list(
            doctors_qs
            .exclude(department__isnull=True)
            .exclude(department__exact="")
            .values("department")
            .annotate(total=Count("id"))
            .order_by("-total")[:8]
        )

        # =====================================================
        # TECHNICIANS
        # =====================================================

        context["technicians_by_status"] = (
            technicians_qs
            .values("status")
            .annotate(total=Count("id"))
            .order_by("-total")
        )

        context["active_technicians"] = technicians_qs.filter(
            status=Technician.Status.ACTIVE
        ).count()

        context["recent_technicians"] = (
            technicians_qs
            .select_related("organization", "user")
            .order_by("-created_at")[:6]
        )

        # =====================================================
        # PATIENT OVERVIEW
        # =====================================================

        context["patients_by_status"] = (
            patients_qs
            .values("status")
            .annotate(total=Count("id"))
            .order_by("-total")
        )

        context["recent_patients"] = (
            patients_qs
            .select_related("organization")
            .order_by("-created_at")[:8]
        )

        context["recently_registered_patients"] = patients_qs.filter(
            created_at__gte=last_30_days
        ).count()

        # =====================================================
        # MEDICAL STUDIES
        # =====================================================

        context["studies_by_modality"] = (
            studies_qs
            .values("modality")
            .annotate(total=Count("id"))
            .order_by("-total")
        )

        context["studies_by_status"] = (
            studies_qs
            .values("status")
            .annotate(total=Count("id"))
            .order_by("-total")
        )

        context["studies_by_priority"] = (
            studies_qs
            .values("priority")
            .annotate(total=Count("id"))
            .order_by("-total")
        )

        context["recent_studies"] = (
            studies_qs
            .select_related(
                "organization",
                "patient",
                "referring_doctor",
                "assigned_technician",
            )
            .order_by("-study_date")[:8]
        )

        context["recent_ct_studies"] = (
            studies_qs
            .filter(modality=Study.Modality.CT)
            .select_related("organization", "patient")
            .order_by("-study_date")[:6]
        )

        context["urgent_studies"] = (
            studies_qs
            .filter(
                priority__in=[
                    Study.Priority.URGENT,
                    Study.Priority.STAT,
                ]
            )
            .exclude(status=Study.Status.CANCELLED)
            .select_related("organization", "patient")
            .order_by("-study_date")[:8]
        )

        # =====================================================
        # DICOM AND IMAGING
        # =====================================================

        context["imaging_by_import_status"] = (
            series_qs
            .values("import_status")
            .annotate(total=Count("id"))
            .order_by("-total")
        )

        context["imaging_by_modality"] = (
            series_qs
            .values("modality")
            .annotate(total=Count("id"))
            .order_by("-total")
        )

        context["recent_imaging_series"] = (
            series_qs
            .select_related("organization", "study")
            .order_by("-uploaded_at")[:8]
        )

        context["recent_imaging_instances"] = (
            instances_qs
            .select_related("organization", "series", "series__study")
            .order_by("-created_at")[:8]
        )

        from django.db.models import Sum
        # Storage overview for imaging data (series and instances).
        context["imaging_storage"] = {
            "total_instances": instances_qs.count(),
            "total_series": series_qs.count(),
            "total_size_bytes": (
                    instances_qs.aggregate(total=Sum("file_size_bytes"))["total"] or 0
            ),
        }

        # Actual file sizes are available on ImagingInstance.
        from django.db.models import Sum

        context["imaging_storage"]["total_size_bytes"] = (
            instances_qs.aggregate(
                total=Sum("file_size_bytes")
            )["total"] or 0
        )

        # =====================================================
        # MEDICAL REPORTS
        # =====================================================

        context["reports_by_status"] = (
            reports_qs
            .values("status")
            .annotate(total=Count("id"))
            .order_by("-total")
        )

        context["recent_reports"] = (
            reports_qs
            .select_related(
                "organization",
                "study",
                "study__patient",
                "created_by",
                "finalized_by",
            )
            .order_by("-created_at")[:8]
        )

        context["report_addenda_count"] = ReportAddendum.objects.count()

        context["finalized_reports"] = reports_qs.filter(
            status=Report.Status.FINAL
        ).count()

        context["draft_reports"] = reports_qs.filter(
            status=Report.Status.DRAFT
        ).count()

        # =====================================================
        # AI PLATFORM AND PROCESSING
        # =====================================================

        context["ai_models"] = (
            ai_models_qs
            .annotate(
                versions_count=Count("versions", distinct=True),
                evaluations_count=Count(
                    "versions__evaluations",
                    distinct=True,
                ),
            )
            .order_by("name")
        )

        context["active_ai_models"] = ai_models_qs.filter(
            is_active=True
        ).count()

        context["ai_versions_by_modality"] = (
            ai_versions_qs
            .values("modality")
            .annotate(total=Count("id"))
            .order_by("-total")
        )

        context["ai_versions_by_task"] = (
            ai_versions_qs
            .values("task_type")
            .annotate(total=Count("id"))
            .order_by("-total")
        )

        context["ai_jobs_by_status"] = (
            ai_jobs_qs
            .values("status")
            .annotate(total=Count("id"))
            .order_by("-total")
        )

        context["ai_jobs_by_priority"] = (
            ai_jobs_qs
            .values("priority")
            .annotate(total=Count("id"))
            .order_by("-total")
        )

        context["recent_ai_jobs"] = (
            ai_jobs_qs
            .select_related(
                "organization",
                "study",
                "model_version",
                "model_version__model",
                "requested_by",
            )
            .order_by("-created_at")[:8]
        )

        context["recent_ai_artifacts"] = (
            ai_artifacts_qs
            .select_related(
                "organization",
                "study",
                "job",
            )
            .order_by("-created_at")[:8]
        )

        context["ai_evaluations_count"] = ModelEvaluation.objects.count()

        # =====================================================
        # AUDIT AND PLATFORM ACTIVITY
        # =====================================================

        context["recent_audit_events"] = (
            audit_qs
            .select_related("actor", "organization")
            .order_by("-created_at")[:10]
        )

        context["audit_by_action"] = (
            audit_qs
            .values("action")
            .annotate(total=Count("id"))
            .order_by("-total")
        )

        context["audit_by_severity"] = (
            audit_qs
            .values("severity")
            .annotate(total=Count("id"))
            .order_by("-total")
        )

        context["audit_activity"] = {
            "last_7_days": audit_qs.filter(
                created_at__gte=last_7_days
            ).count(),

            "last_30_days": audit_qs.filter(
                created_at__gte=last_30_days
            ).count(),

            "critical": audit_qs.filter(
                severity=AuditEvent.Severity.CRITICAL
            ).count(),

            "warnings": audit_qs.filter(
                severity=AuditEvent.Severity.WARNING
            ).count(),
        }

        # =====================================================
        # PLATFORM USERS
        # =====================================================

        context["users_by_platform_role"] = (
            User.objects
            .values("platform_role")
            .annotate(total=Count("id"))
            .order_by("-total")
        )

        context["users_activity"] = {
            "total": User.objects.count(),
            "active": User.objects.filter(is_active=True).count(),
            "inactive": User.objects.filter(is_active=False).count(),
            "platform_admins": User.objects.filter(
                platform_role=User.PlatformRole.PLATFORM_ADMIN
            ).count(),
            "recent": User.objects.filter(
                date_joined__gte=last_30_days
            ).count(),
        }

        # =====================================================
        # GEOGRAPHICAL OVERVIEW
        # =====================================================

        context["best_locations"] = list(
            organizations_qs
            .filter(is_active=True)
            .values(
                "city__name",
                "state__name",
                "country__id",
                "country__name",
            )
            .annotate(
                total_organizations=Count("id", distinct=True),
                total_doctors=Count("doctors", distinct=True),
                total_patients=Count("patients", distinct=True),
                total_studies=Count("imaging_studies", distinct=True),
            )
            .order_by("-total_organizations", "city__name")[:8]
        )

        # =====================================================
        # PLATFORM COUNTERS
        # =====================================================

        context["counters"] = {
            "organizations": organizations_qs.count(),
            "active_organizations": organizations_qs.filter(
                is_active=True
            ).count(),

            "experts": doctors_qs.count(),
            "active_doctors": doctors_qs.filter(
                status=Doctor.Status.ACTIVE
            ).count(),

            "technicians": technicians_qs.count(),
            "patients": patients_qs.count(),

            "studies": studies_qs.count(),
            "ct_studies": studies_qs.filter(
                modality=Study.Modality.CT
            ).count(),

            "imaging_series": series_qs.count(),
            "dicom_instances": instances_qs.count(),

            "reports": reports_qs.count(),
            "finalized_reports": reports_qs.filter(
                status=Report.Status.FINAL
            ).count(),

            "ai_models": ai_models_qs.count(),
            "ai_jobs": ai_jobs_qs.count(),
            "successful_ai_jobs": ai_jobs_qs.filter(
                status=ProcessingJob.Status.SUCCEEDED
            ).count(),

            "audit_events": audit_qs.count(),
            "countries": organizations_qs.exclude(
                country__isnull=True
            ).values("country").distinct().count(),

            "registered_users": User.objects.count(),
        }

        # =====================================================
        # RECENT PLATFORM RECORDS
        # =====================================================

        context["recent_organizations"] = (
            organizations_qs
            .select_related("owned_by", "country")
            .order_by("-created_on")[:8]
        )

        context["recent_doctors"] = (
            doctors_qs
            .select_related("organization", "user")
            .order_by("-created_at")[:8]
        )

        context["recent_platform_users"] = (
            User.objects
            .order_by("-date_joined")[:8]
        )

        # =====================================================
        # DASHBOARD DATE CONTEXT
        # =====================================================

        context["dashboard_date"] = timezone.localdate()
        context["dashboard_updated_at"] = now

        return context
