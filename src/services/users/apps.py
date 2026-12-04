from django.apps import AppConfig


class UsersConfig(AppConfig):
    name = 'src.services.users'
    verbose_name = 'User'
    default_auto_field = 'django.db.models.BigAutoField'

    def ready(self):
        import src.services.users.signals
