
from django.urls import path

from src.website.views import (
    HomePageView,
    PlatformPageView,
    ImagingPageView,
    ProcessingPageView,
    VisualizationPageView,
    WorkflowPageView,
    AudiencePageView,
    AboutPageView,
    ResponsibleAIPageView,
    ContactPageView,
)

app_name = "website"

urlpatterns = [
    # Main landing page
    path("", HomePageView.as_view(), name="home"),

    # Platform pages
    path("platform/", PlatformPageView.as_view(), name="platform"),
    path("medical-imaging/", ImagingPageView.as_view(), name="imaging"),
    path("ai-processing/", ProcessingPageView.as_view(), name="processing"),
    path("3d-visualization/", VisualizationPageView.as_view(), name="visualization"),
    path("workflow/", WorkflowPageView.as_view(), name="workflow"),

    # Information pages
    path("who-its-for/", AudiencePageView.as_view(), name="audience"),
    path("about/", AboutPageView.as_view(), name="about"),
    path("responsible-ai/", ResponsibleAIPageView.as_view(), name="responsible_ai"),
    path("contact/", ContactPageView.as_view(), name="contact"),
]
