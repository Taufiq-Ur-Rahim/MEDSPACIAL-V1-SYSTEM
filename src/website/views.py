
from django.views.generic import TemplateView


class HomePageView(TemplateView):
    """
    Public MedSpatial landing page.

    This view provides presentation context only.
    Operational medical and organization records must
    remain within their respective authenticated modules.
    """

    template_name = "website/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # =====================================================
        # PLATFORM INFORMATION
        # =====================================================

        context["platform"] = {
            "name": "MedSpatial",
            "tagline": (
                "AI-Assisted 2D-to-3D Medical Imaging "
                "and Spatial Anatomy Visualization Platform"
            ),
            "description": (
                "An integrated medical imaging platform combining "
                "DICOM workflows, AI-assisted CT processing, "
                "anatomical segmentation, and interactive "
                "3D spatial visualization."
            ),
            "primary_modality": "CT",
            "secondary_modality": "X-Ray",
            "current_focus": "CT-based volumetric imaging",
        }

        # =====================================================
        # PLATFORM CAPABILITIES
        # =====================================================

        context["platform_capabilities"] = [
            {
                "title": "Medical Image Management",
                "description": (
                    "Manage patients, imaging studies, DICOM "
                    "series, and imaging instances."
                ),
                "icon": "fa-folder-open",
                "section": "imaging",
            },
            {
                "title": "2D Medical Imaging",
                "description": (
                    "Review and navigate medical imaging data "
                    "through dedicated visualization tools."
                ),
                "icon": "fa-images",
                "section": "imaging",
            },
            {
                "title": "AI-Assisted Processing",
                "description": (
                    "Use AI-based imaging pipelines for "
                    "anatomical segmentation and processing."
                ),
                "icon": "fa-brain",
                "section": "responsible-ai",
            },
            {
                "title": "3D Anatomy Visualization",
                "description": (
                    "Explore segmented anatomical structures "
                    "through interactive 3D visualization."
                ),
                "icon": "fa-cubes",
                "section": "visualization",
            },
            {
                "title": "Spatial Measurements",
                "description": (
                    "Work with measurements, annotations, "
                    "and anatomical spatial information."
                ),
                "icon": "fa-ruler-combined",
                "section": "visualization",
            },
            {
                "title": "Medical Education",
                "description": (
                    "Support anatomical learning through "
                    "interactive visualization and educational tools."
                ),
                "icon": "fa-graduation-cap",
                "section": "audience",
            },
        ]

        # =====================================================
        # PLATFORM WORKFLOW
        # =====================================================

        context["workflow_steps"] = [
            {
                "number": "01",
                "title": "Organization Setup",
                "description": (
                    "Establish an organization and configure "
                    "authorized team access."
                ),
                "icon": "fa-hospital",
            },
            {
                "number": "02",
                "title": "Patient and Study Management",
                "description": (
                    "Create patient records and organize "
                    "medical imaging studies."
                ),
                "icon": "fa-file-medical",
            },
            {
                "number": "03",
                "title": "AI-Assisted Processing",
                "description": (
                    "Process supported CT imaging through "
                    "the available AI pipeline."
                ),
                "icon": "fa-microchip",
            },
            {
                "number": "04",
                "title": "3D Visualization",
                "description": (
                    "Explore generated anatomical structures "
                    "and spatial information."
                ),
                "icon": "fa-cubes",
            },
            {
                "number": "05",
                "title": "Review and Reporting",
                "description": (
                    "Review findings, measurements, annotations, "
                    "and structured reports."
                ),
                "icon": "fa-clipboard-list",
            },
        ]

        # =====================================================
        # TARGET USERS
        # =====================================================

        context["target_users"] = [
            {
                "title": "Medical Professionals",
                "description": (
                    "Imaging review, anatomical visualization, "
                    "measurements, and documented findings."
                ),
                "icon": "fa-user-doctor",
            },
            {
                "title": "Medical Students",
                "description": (
                    "Interactive anatomical exploration "
                    "and medical learning."
                ),
                "icon": "fa-user-graduate",
            },
            {
                "title": "Teachers and Educators",
                "description": (
                    "Anatomical visualization, teaching "
                    "resources, and educational assessments."
                ),
                "icon": "fa-chalkboard-user",
            },
            {
                "title": "Healthcare Organizations",
                "description": (
                    "Organization-based access, team management, "
                    "and imaging workflows."
                ),
                "icon": "fa-hospital",
            },
        ]

        # =====================================================
        # IMAGING SCOPE
        # =====================================================

        context["imaging_scope"] = {
            "primary": {
                "name": "CT Imaging",
                "status": "Current Development Focus",
                "description": (
                    "CT-based volumetric processing, "
                    "AI-assisted segmentation, and 3D anatomy."
                ),
            },
            "secondary": {
                "name": "X-Ray Imaging",
                "status": "Secondary Modality",
                "description": (
                    "Secondary imaging modality within "
                    "the broader platform scope."
                ),
            },
            "future": {
                "name": "MRI Imaging",
                "status": "Planned Extension",
                "description": (
                    "Future modality support designed to "
                    "reuse the platform's imaging architecture."
                ),
            },
        }

        # =====================================================
        # RESPONSIBLE AI
        # =====================================================

        context["responsible_ai"] = {
            "title": "AI Assistance. Professional Judgment.",
            "description": (
                "MedSpatial is designed to support medical "
                "imaging workflows through AI-assisted processing "
                "and visualization. AI-generated outputs require "
                "appropriate professional review."
            ),
            "principles": [
                "AI-assisted rather than autonomous diagnosis.",
                "Reviewable imaging and segmentation outputs.",
                "Measurements and findings remain connected "
                "to their source study.",
                "Clinical decisions remain the responsibility "
                "of qualified healthcare professionals.",
            ],
        }

        # =====================================================
        # PUBLIC WEBSITE NAVIGATION
        # =====================================================

        context["website_navigation"] = [
            {
                "title": "Platform",
                "anchor": "#capabilities",
            },
            {
                "title": "Medical Imaging",
                "anchor": "#imaging",
            },
            {
                "title": "3D Visualization",
                "anchor": "#visualization",
            },
            {
                "title": "Workflow",
                "anchor": "#workflow",
            },
            {
                "title": "Responsible AI",
                "anchor": "#responsible-ai",
            },
        ]

        return context
