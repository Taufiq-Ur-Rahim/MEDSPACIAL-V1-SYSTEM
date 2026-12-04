from django.apps import AppConfig

class PatientsConfig(AppConfig):
    name = 'src.services.patients'
    verbose_name = 'Patient'
    verbose_name_plural = 'Patients'
    default_auto_field = 'django.db.models.BigAutoField'