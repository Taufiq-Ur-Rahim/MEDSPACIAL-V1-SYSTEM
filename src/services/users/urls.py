from django.urls import path

from src.services.users.views import (
    UserListView,
    UserCreateView,
    UserDetailView,
    UserUpdateView,
    UserDeleteView,
    UserPasswordResetView,
)

app_name = "users"

urlpatterns = [
    path("users/", UserListView.as_view(), name="user_list"),
    path("users/create/", UserCreateView.as_view(), name="user_create"),
    path("users/<str:pk>/", UserDetailView.as_view(), name="user_detail"),
    path("users/<str:pk>/update/", UserUpdateView.as_view(), name="user_update"),
    path("users/<str:pk>/delete/", UserDeleteView.as_view(), name="user_delete"),
    path(
        "users/<str:pk>/password/reset/",
        UserPasswordResetView.as_view(),
        name="user_password_reset",
    ),
]