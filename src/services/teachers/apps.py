from django.apps import AppConfig

class TeachersConfig(AppConfig):
    name = 'src.services.teachers'
    verbose_name = 'Teacher'
    verbose_name_plural = 'Teachers'
    default_auto_field = 'django.db.models.BigAutoField'