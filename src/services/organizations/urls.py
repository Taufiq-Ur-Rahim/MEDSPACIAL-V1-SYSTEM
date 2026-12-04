from django.urls import path

from src.services.organizations.views import (
    OrganizationListView,
    OrganizationDetailView,
    OrganizationCreateView,
    OrganizationUpdateView,
    OrganizationMemberListView,
    OrganizationMemberCreateView,
    OrganizationMemberUpdateView,
    OrganizationMemberDeleteView,
)

app_name = "organizations"

urlpatterns = [
    # Organization management
    path(
        "organization/",
        OrganizationListView.as_view(),
        name="organization_list",
    ),
    path(
        "organization/create/",
        OrganizationCreateView.as_view(),
        name="organization_create",
    ),
    path(
        "organization/<str:pk>/",
        OrganizationDetailView.as_view(),
        name="organization_detail",
    ),
    path(
        "organization/<str:pk>/update/",
        OrganizationUpdateView.as_view(),
        name="organization_update",
    ),

    # Organization member management
    path(
        "organization/<str:organization_pk>/members/",
        OrganizationMemberListView.as_view(),
        name="organization_member_list",
    ),
    path(
        "organization/<str:organization_pk>/members/create/",
        OrganizationMemberCreateView.as_view(),
        name="organization_member_create",
    ),
    path(
        "organization/<str:organization_pk>/members/<str:pk>/update/",
        OrganizationMemberUpdateView.as_view(),
        name="organization_member_update",
    ),
    path(
        "organization/<str:organization_pk>/members/<str:pk>/delete/",
        OrganizationMemberDeleteView.as_view(),
        name="organization_member_delete",
    ),
]