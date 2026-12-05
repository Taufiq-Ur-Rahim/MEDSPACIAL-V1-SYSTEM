from django.apps import AppConfig


class StripeConfig(AppConfig):
    default_auto_field = 'django.db.adapters.BigAutoField'
    name = 'src.apps.stripe'

    def ready(self):
        import src.apps.stripe.signals
