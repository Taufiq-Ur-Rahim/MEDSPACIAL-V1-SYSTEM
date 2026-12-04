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
        "",
        OrganizationListView.as_view(),
        name="organization_list",
    ),
    path(
        "create/",
        OrganizationCreateView.as_view(),
        name="organization_create",
    ),
    path(
        "<str:pk>/",
        OrganizationDetailView.as_view(),
        name="organization_detail",
    ),
    path(
        "<str:pk>/update/",
        OrganizationUpdateView.as_view(),
        name="organization_update",
    ),

    # Organization member management
    path(
        "<str:organization_pk>/members/",
        OrganizationMemberListView.as_view(),
        name="organization_member_list",
    ),
    path(
        "<str:organization_pk>/members/create/",
        OrganizationMemberCreateView.as_view(),
        name="organization_member_create",
    ),
    path(
        "<str:organization_pk>/members/<str:pk>/update/",
        OrganizationMemberUpdateView.as_view(),
        name="organization_member_update",
    ),
    path(
        "<str:organization_pk>/members/<str:pk>/delete/",
        OrganizationMemberDeleteView.as_view(),
        name="organization_member_delete",
    ),
]