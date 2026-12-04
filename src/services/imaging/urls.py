from django.urls import path

from .views import (
    ImagingSeriesListView,
    ImagingSeriesDetailView,
    ImagingUploadView,
    ImagingInstanceDownloadView,
)


app_name = "imaging"


urlpatterns = [
    path(
        "imaging/",
        ImagingSeriesListView.as_view(),
        name="series_list",
    ),

    path(
        "imaging/upload/",
        ImagingUploadView.as_view(),
        name="series_upload",
    ),

    path(
        "imaging/series/<str:pk>/",
        ImagingSeriesDetailView.as_view(),
        name="series_detail",
    ),

    path(
        "imaging/series/<str:series_pk>/instances/<str:instance_pk>/download/",
        ImagingInstanceDownloadView.as_view(),
        name="instance_download",
    ),
]