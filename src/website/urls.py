from django.urls import path

from src.website.views import HomePageView

app_name = "website"

urlpatterns = [
    path("", HomePageView.as_view(), name="home"),
]