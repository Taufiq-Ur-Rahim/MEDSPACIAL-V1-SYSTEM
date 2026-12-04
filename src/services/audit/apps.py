from django.apps import AppConfig

class AuditConfig(AppConfig):
    name = 'src.services.audit'
    verbose_name = 'Audit'
    verbose_name_plural = 'Audits'
    default_auto_field = 'django.db.models.BigAutoField'