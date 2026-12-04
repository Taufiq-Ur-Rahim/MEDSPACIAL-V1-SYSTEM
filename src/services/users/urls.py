
from django.urls import path

from src.services.users.views import (
    CrossAuthView,
    UserListView,
    UserCreateView,
    UserDetailView,
    UserUpdateView,
    UserDeleteView,
    UserPasswordResetView,
    UserAccountUpdateView,
    UserPasswordChangeView,
    UserPasswordChangeDoneView,
)


app_name = "users"


urlpatterns = [

    # Authentication routing
    path(
        "cross-auth/",
        CrossAuthView.as_view(),
        name="cross-auth",
    ),

    # Platform user management
    path(
        "users/",
        UserListView.as_view(),
        name="user_list",
    ),

    path(
        "users/create/",
        UserCreateView.as_view(),
        name="user_create",
    ),

    path(
        "users/<int:pk>/",
        UserDetailView.as_view(),
        name="user_detail",
    ),

    path(
        "users/<int:pk>/update/",
        UserUpdateView.as_view(),
        name="user_update",
    ),

    path(
        "users/<int:pk>/delete/",
        UserDeleteView.as_view(),
        name="user_delete",
    ),

    # Administrator password management
    path(
        "users/<int:pk>/password/reset/",
        UserPasswordResetView.as_view(),
        name="user_password_reset",
    ),

    # Personal account management
    path(
        "account/",
        UserAccountUpdateView.as_view(),
        name="account_update",
    ),

    path(
        "account/password/change/",
        UserPasswordChangeView.as_view(),
        name="password_change",
    ),

    path(
        "account/password/change/done/",
        UserPasswordChangeDoneView.as_view(),
        name="password_change_done",
    ),

]
