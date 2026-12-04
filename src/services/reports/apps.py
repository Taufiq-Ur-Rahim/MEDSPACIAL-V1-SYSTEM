from django.apps import AppConfig

class ReportsConfig(AppConfig):
    name = 'src.services.reports'
    verbose_name = 'Report'
    verbose_name_plural = 'Reports'
    default_auto_field = 'django.db.models.BigAutoField'