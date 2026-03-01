from django.apps import AppConfig


class RecordsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'records'
    verbose_name = 'Vehicle Records'

    def ready(self):
        import records.signals  # noqa: F401 — connects the pre_save signal
