from django.apps import AppConfig


class OrganizationsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'src.services.organizations'

    def ready(self):
        # Import signals here to avoid circular import issues
        import src.services.organizations.signals
