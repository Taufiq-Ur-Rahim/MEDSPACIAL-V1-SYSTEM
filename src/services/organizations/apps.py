from django.apps import AppConfig


class OrganizationsConfig(AppConfig):
    name = 'src.services.organizations'
    verbose_name = 'Organizations'
    default_auto_field = 'django.db.models.BigAutoField'

    def ready(self):
        # Import signals here to avoid circular import issues
        import src.services.organizations.signals
