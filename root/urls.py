from django.contrib import admin
from django.urls import path, include, re_path
from django.views.static import serve

from root.settings import ENVIRONMENT,MEDIA_ROOT, STATIC_ROOT
from src.core.handlers import (
    handler404, handler500
)

urlpatterns = []

""" HANDLERS ------------------------------------------------------------------------------------------------------- """
handler404 = handler404
handler500 = handler500

""" INTERNAL REQUIRED APPS ----------------------------------------------------------------------------------------- """
urlpatterns += [
    path('', include('src.apps.whisper.urls')),
    path("chaining/", include("smart_selects.urls")),

]

""" EXTERNAL REQUIRED APPS ----------------------------------------------------------------------------------------- """
urlpatterns += [
    path('admin/', admin.site.urls),
    path('accounts/', include('allauth.urls')),
    path('', include("src.website.urls"), name="website"),
    path('', include('src.services.accounts.urls'), name="accounts"),
    path('', include("src.services.users.urls"), name="users"),
    path('', include("src.services.organizations.urls"), name="organizations"),
    path('', include("src.services.doctors.urls"), name="doctors"),
    path('', include("src.services.technicians.urls"), name="technicians"),
    path('', include("src.services.patients.urls"), name="patients"),
    path('', include("src.services.studies.urls"), name="studies"),
    path('', include("src.services.imaging.urls"), name="imaging"),
    path('', include("src.services.reports.urls"), name="reports"),
    path('', include("src.services.audit.urls"), name="audit"),
    # path('inbox/notifications/', include('notifications.urls', namespace='notifications')),

]

""" STATIC AND MEDIA FILES ----------------------------------------------------------------------------------------- """
urlpatterns += [
    re_path(r'^media/(?P<path>.*)$', serve, {'document_root': MEDIA_ROOT}),
    re_path(r'^static/(?P<path>.*)$', serve, {'document_root': STATIC_ROOT}),
]

""" DEVELOPMENT ONLY -------------------------------------------------------------------------------------------- """
if ENVIRONMENT != 'server':
    urlpatterns += [
        path("__reload__/", include("django_browser_reload.urls"))
    ]