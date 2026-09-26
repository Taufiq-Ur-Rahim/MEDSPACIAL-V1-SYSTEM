from django.urls import include, path

from src.external_api.docs import get_swagger_doc_schema_view

app_name = 'external_api'
urlpatterns = []

""" TO LEARN SWAGGER - https://drf-yasg.readthedocs.io/en/stable/readme.html --------------------------------------- """
schema_view = get_swagger_doc_schema_view()
urlpatterns += [
    path('external_api/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    path('auth/', include('src.external_api.auth.urls', namespace='auth')),
]