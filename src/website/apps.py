from django.apps import AppConfig

class WebsiteConfig(AppConfig):
    name = 'src.services.website'
    verbose_name = 'Website'
    verbose_name_plural = 'Websites'
    default_auto_field = 'django.db.models.BigAutoField'