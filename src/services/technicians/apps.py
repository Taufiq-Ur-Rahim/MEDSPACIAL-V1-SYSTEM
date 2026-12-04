from django.apps import AppConfig

class TechniciansConfig(AppConfig):
    name = 'src.services.technicians'
    verbose_name = 'Technician'
    verbose_name_plural = 'Technicians'
    default_auto_field = 'django.db.models.BigAutoField'