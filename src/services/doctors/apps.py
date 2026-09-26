from django.apps import AppConfig

class DoctorsConfig(AppConfig):
    name = 'src.services.doctors'
    verbose_name = 'Doctor'
    verbose_name_plural = 'Doctors'
    default_auto_field = 'django.db.models.BigAutoField'

    def ready(self):
        import src.services.doctors.signals