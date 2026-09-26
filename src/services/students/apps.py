from django.apps import AppConfig

class StudentsConfig(AppConfig):
    name = 'src.services.students'
    verbose_name = 'Student'
    verbose_name_plural = 'Students'
    default_auto_field = 'django.db.models.BigAutoField'