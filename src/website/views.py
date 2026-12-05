
from django.views.generic import TemplateView


# ============================================================
# PUBLIC WEBSITE CONTENT
# ============================================================

PUBLIC_SITE = {
    "name": "MedSpatial",
    "tagline": (
        "AI-Assisted 2D-to-3D Medical Imaging "
        "and Spatial Anatomy Visualization Platform"
    ),
    "description": (
        "MedSpatial brings medical imaging workflows, "
        "AI-assisted processing, anatomical segmentation, "
        "and interactive 3D visualization into one connected platform."
    ),
    "navigation": [
        {"title": "Home", "url_name": "website:home"},
        {"title": "Platform", "url_name": "website:platform"},
        {"title": "Medical Imaging", "url_name": "website:imaging"},
        {"title": "3D Visualization", "url_name": "website:visualization"},
        {"title": "Workflow", "url_name": "website:workflow"},
        {"title": "About", "url_name": "website:about"},
    ],
    "modalities": {
        "primary": "CT",
        "secondary": "X-Ray",
        "future": "MRI",
    },
}


PLATFORM_CAPABILITIES = [
    {
        "title": "Medical Image Management",
        "description": (
            "Organize patients, imaging studies, DICOM series "
            "and imaging instances within an organization-based workspace."
        ),
        "icon": "fa-folder-open",
        "section": "imaging",
    },
    {
        "title": "2D Medical Imaging",
        "description": (
            "Review medical image slices and navigate imaging "
            "data while keeping the source study accessible."
        ),
        "icon": "fa-images",
        "section": "imaging",
    },
    {
        "title": "AI-Assisted Processing",
        "description": (
            "Use supported AI imaging pipelines for anatomical "
            "segmentation and volumetric image processing."
        ),
        "icon": "fa-brain",
        "section": "processing",
    },
    {
        "title": "3D Anatomy Visualization",
        "description": (
            "Explore segmented anatomical structures through "
            "interactive three-dimensional visualization."
        ),
        "icon": "fa-cubes",
        "section": "visualization",
    },
    {
        "title": "Spatial Measurements",
        "description": (
            "Review spatial information, measurements and "
            "annotations in relation to the source imaging study."
        ),
        "icon": "fa-ruler-combined",
        "section": "visualization",
    },
    {
        "title": "Medical Education",
        "description": (
            "Support anatomical learning through interactive "
            "visualization and structured educational activities."
        ),
        "icon": "fa-graduation-cap",
        "section": "education",
    },
]


PLATFORM_WORKFLOW = [
    {
        "number": "01",
        "title": "Organization Setup",
        "description": (
            "Create an organization workspace and configure "
            "authorized access for its team members."
        ),
        "icon": "fa-hospital",
    },
    {
        "number": "02",
        "title": "Patient and Study Management",
        "description": (
            "Register patient information and organize "
            "the associated medical imaging studies."
        ),
        "icon": "fa-file-medical",
    },
    {
        "number": "03",
        "title": "DICOM Image Management",
        "description": (
            "Upload and organize imaging data, including "
            "DICOM studies, series and instances."
        ),
        "icon": "fa-images",
    },
    {
        "number": "04",
        "title": "AI-Assisted Processing",
        "description": (
            "Run the supported CT processing pipeline and "
            "produce reviewable anatomical segmentation outputs."
        ),
        "icon": "fa-microchip",
    },
    {
        "number": "05",
        "title": "3D Visualization",
        "description": (
            "Explore generated anatomical structures and "
            "their spatial relationship to the source scan."
        ),
        "icon": "fa-cubes",
    },
    {
        "number": "06",
        "title": "Review and Reporting",
        "description": (
            "Review findings, measurements and annotations "
            "and prepare structured documentation."
        ),
        "icon": "fa-clipboard-list",
    },
]


TARGET_USERS = [
    {
        "title": "Medical Professionals",
        "description": (
            "Review imaging studies, explore anatomical "
            "visualizations and document measurements and findings."
        ),
        "icon": "fa-user-doctor",
    },
    {
        "title": "Medical Students",
        "description": (
            "Explore anatomical structures and understand "
            "medical imaging through interactive visualization."
        ),
        "icon": "fa-user-graduate",
    },
    {
        "title": "Teachers and Educators",
        "description": (
            "Use spatial anatomy visualization to support "
            "teaching, demonstrations and learning activities."
        ),
        "icon": "fa-chalkboard-user",
    },
    {
        "title": "Healthcare Organizations",
        "description": (
            "Coordinate imaging workflows through organization-based "
            "workspaces and authorized team access."
        ),
        "icon": "fa-hospital",
    },
    {
        "title": "Imaging Technicians",
        "description": (
            "Support imaging intake, study organization "
            "and processing workflows."
        ),
        "icon": "fa-user-gear",
    },
]


IMAGING_SCOPE = [
    {
        "name": "CT Imaging",
        "status": "Current Development Focus",
        "description": (
            "CT-based volumetric processing, AI-assisted "
            "anatomical segmentation and 3D visualization."
        ),
        "icon": "fa-layer-group",
    },
    {
        "name": "X-Ray Imaging",
        "status": "Secondary Modality",
        "description": (
            "A secondary imaging modality within the broader "
            "medical imaging platform scope."
        ),
        "icon": "fa-x-ray",
    },
    {
        "name": "MRI Imaging",
        "status": "Planned Extension",
        "description": (
            "Future modality support designed to extend "
            "the platform's imaging architecture."
        ),
        "icon": "fa-magnet",
    },
]


RESPONSIBLE_AI = {
    "title": "AI Assistance. Professional Judgment.",
    "description": (
        "MedSpatial is designed to support medical imaging "
        "workflows through AI-assisted processing, segmentation "
        "and visualization. AI-generated outputs require "
        "appropriate professional review."
    ),
    "principles": [
        "AI supports imaging workflows; it does not independently diagnose.",
        "Segmentation and processing outputs remain reviewable.",
        "Measurements and findings remain connected to their source study.",
        "Clinical decisions remain the responsibility of qualified professionals.",
    ],
}


# ============================================================
# SHARED PUBLIC WEBSITE VIEW
# ============================================================

class PublicWebsiteView(TemplateView):
    """
    Base view for public MedSpatial pages.

    Public pages use static presentation context only.
    Patient, organization, imaging and clinical records
    remain inside their authenticated application modules.
    """

    page_title = "MedSpatial"
    page_description = ""
    page_eyebrow = ""
    page_heading = ""
    page_subheading = ""
    page_template = None

    def get_template_names(self):
        return [self.page_template]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context.update({
            "public_site": PUBLIC_SITE,
            "page": {
                "title": self.page_title,
                "description": self.page_description,
                "eyebrow": self.page_eyebrow,
                "heading": self.page_heading,
                "subheading": self.page_subheading,
            },
            "platform_capabilities": PLATFORM_CAPABILITIES,
            "workflow_steps": PLATFORM_WORKFLOW,
            "target_users": TARGET_USERS,
            "imaging_scope": IMAGING_SCOPE,
            "responsible_ai": RESPONSIBLE_AI,
        })

        return context


# ============================================================
# HOME PAGE
# ============================================================

class HomePageView(PublicWebsiteView):
    template_name = "website/home.html"
    page_template = "website/home.html"

    page_title = "MedSpatial | See Anatomy Beyond the Scan"
    page_description = (
        "Explore medical imaging workflows, AI-assisted CT processing "
        "and interactive 3D anatomy visualization with MedSpatial."
    )


# ============================================================
# PLATFORM OVERVIEW
# ============================================================

class PlatformPageView(PublicWebsiteView):
    page_template = "website/solutions.html"

    page_title = "MedSpatial Platform"
    page_eyebrow = "THE MEDSPATIAL PLATFORM"
    page_heading = "Medical Imaging, Connected"
    page_subheading = (
        "A connected environment for imaging management, "
        "AI-assisted processing and spatial anatomy visualization."
    )


# ============================================================
# MEDICAL IMAGING
# ============================================================

class ImagingPageView(PublicWebsiteView):
    page_template = "website/imaging.html"

    page_title = "Medical Imaging | MedSpatial"
    page_eyebrow = "MEDICAL IMAGING"
    page_heading = "Keep the Imaging Study at the Center"
    page_subheading = (
        "Organize imaging studies, manage DICOM data and "
        "review medical images within a connected workflow."
    )


# ============================================================
# AI PROCESSING
# ============================================================

class ProcessingPageView(PublicWebsiteView):
    page_template = "website/processing.html"

    page_title = "AI-Assisted Processing | MedSpatial"
    page_eyebrow = "AI-ASSISTED PROCESSING"
    page_heading = "From Volumetric CT Data to Anatomical Segmentation"
    page_subheading = (
        "Use supported imaging pipelines to process CT volumes "
        "and generate anatomical outputs for professional review."
    )


# ============================================================
# 3D VISUALIZATION
# ============================================================

class VisualizationPageView(PublicWebsiteView):
    page_template = "website/visualization.html"

    page_title = "3D Anatomy Visualization | MedSpatial"
    page_eyebrow = "SPATIAL ANATOMY"
    page_heading = "Understand Anatomy in Three Dimensions"
    page_subheading = (
        "Explore segmented anatomical structures and relate "
        "three-dimensional models to their source imaging data."
    )


# ============================================================
# WORKFLOW
# ============================================================

class WorkflowPageView(PublicWebsiteView):
    page_template = "website/workflow.html"

    page_title = "Imaging Workflow | MedSpatial"
    page_eyebrow = "CONNECTED WORKFLOW"
    page_heading = "From Study Intake to Professional Review"
    page_subheading = (
        "Follow the imaging workflow from organization setup "
        "and DICOM management through processing and reporting."
    )


# ============================================================
# AUDIENCE
# ============================================================

class AudiencePageView(PublicWebsiteView):
    page_template = "website/industries.html"

    page_title = "Who MedSpatial Is For"
    page_eyebrow = "BUILT AROUND IMAGING TEAMS"
    page_heading = "Designed for Medical Imaging and Education"
    page_subheading = (
        "A platform concept for healthcare professionals, "
        "students, educators, technicians and organizations."
    )


# ============================================================
# ABOUT MEDSPATIAL
# ============================================================

class AboutPageView(PublicWebsiteView):
    page_template = "website/about_us.html"

    page_title = "About MedSpatial"
    page_eyebrow = "ABOUT MEDSPATIAL"
    page_heading = "Bringing Medical Imaging and Spatial Anatomy Together"
    page_subheading = (
        "MedSpatial is an AI-assisted medical imaging and "
        "spatial anatomy visualization platform."
    )


# ============================================================
# RESPONSIBLE AI
# ============================================================

class ResponsibleAIPageView(PublicWebsiteView):
    page_template = "website/why-medspacial.html"

    page_title = "Responsible AI | MedSpatial"
    page_eyebrow = "RESPONSIBLE AI"
    page_heading = "AI Assistance with Professional Review"
    page_subheading = (
        "Processing and visualization support designed to keep "
        "qualified professionals involved in the review process."
    )


# ============================================================
# CONTACT
# ============================================================

class ContactPageView(PublicWebsiteView):
    page_template = "website/contact.html"

    page_title = "Contact MedSpatial"
    page_eyebrow = "CONTACT"
    page_heading = "Get in Touch"
    page_subheading = (
        "For platform information, project inquiries "
        "and collaboration discussions."
    )
