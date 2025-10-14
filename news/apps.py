from django.apps import AppConfig


class NewsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'news'

    def ready(self):
        # подключаем сигналы
        import news.signals
        # создаем группы и права один раз при старте
        from news.signals import create_groups_and_permissions
        create_groups_and_permissions()
