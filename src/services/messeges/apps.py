from django.apps import AppConfig

class MessagesConfig(AppConfig):
    name = 'src.services.messages'
    verbose_name = 'Message'
    verbose_name_plural = 'Messages'
    default_auto_field = 'django.db.models.BigAutoField'