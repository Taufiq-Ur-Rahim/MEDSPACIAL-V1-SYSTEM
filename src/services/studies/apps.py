from django.apps import AppConfig

class StudiesConfig(AppConfig):
    name = 'src.services.studies'
    verbose_name = 'Study'
    verbose_name_plural = 'Studies'
    default_auto_field = 'django.db.models.BigAutoField'