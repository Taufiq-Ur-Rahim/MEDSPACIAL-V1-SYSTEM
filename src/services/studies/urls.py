
from django.urls import path

from .views import (
    StudyListView,
    StudyDetailView,
    StudyCreateView,
    StudyUpdateView,
    StudyDeleteView,
)

app_name = "studies"

urlpatterns = [
    path("studies/", StudyListView.as_view(), name="study_list"),
    path("studies/create/", StudyCreateView.as_view(), name="study_create"),
    path("studies/<str:pk>/", StudyDetailView.as_view(), name="study_detail"),
    path("studies/<str:pk>/update/", StudyUpdateView.as_view(), name="study_update"),
    path("studies/<str:pk>/delete/", StudyDeleteView.as_view(), name="study_delete"),
]
