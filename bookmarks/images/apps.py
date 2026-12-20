from django.apps import AppConfig


class ImagesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'images'

    def ready(self):
        # Django вызывает ready(), когда реестр приложений и модели подготовлены.
        # Импорт выполняет код signals.py: @receiver подключает users_like_changed
        # к m2m_changed для промежуточной модели Image.users_like.through.
        # Поэтому представлению не нужно вызывать обработчик вручную:
        # Django вызывает его при изменении связи через её менеджер.
        # Здесь выполняется регистрация обработчика, а не пересчёт лайков в БД.
        import images.signals
