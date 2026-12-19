from django.db import models
from django.conf import settings
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType

# Create your models here.

# Модель Action используется для хранения действий пользователя.
# Одна запись описывает, кто (user), что сделал (verb), когда (created)
# и над каким объектом (target). Например, Палома likes изображение №6.
# Объектом может быть Image или User, поэтому его задаём парой
# «тип модели + первичный ключ записи», а получаем через target.
class Action(models.Model):
    # Пользователь, выполнивший действие
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name='actions',
        on_delete=models.CASCADE
    )
    # Глагол, описывающий действие, выполненное пользователем
    verb = models.CharField(max_length=255)
    created = models.DateTimeField(auto_now_add=True)
    # target_ct - поле ForeignKey, указывает на модель ContentType
    # ContentType описывает модель целиком, например app_label='images', model='image'.
    # В столбце target_ct_id хранится id этой записи ContentType.
    # Это НЕ id картинки. Через ContentType Django определяет, в какой модели искать.
    target_ct = models.ForeignKey(
        ContentType,
        blank=True,
        null=True,
        related_name='target_obj',
        on_delete=models.CASCADE
    )
    # target_id для хранения первичного ключа связанного объекта
    # Например, 6 означает запись с pk=6 в модели, указанной через target_ct.
    # Одного числа недостаточно: Image(pk=6) и User(pk=6) — разные объекты.
    # Это обычное числовое поле, а не ForeignKey к таблице изображения или пользователя.
    target_id = models.PositiveIntegerField(null=True, blank=True)
    # target - поле GenericForeignKey для связанного объекта на основе комбинации двух
    # предыдущих полей. Не будет создано в БД, в отличие от target_ct и target_id.
    # Имена аргументов указывают, какие поля использовать для типа и ключа объекта.
    # При чтении action.target Django берёт модель из action.target_ct
    # и получает в ней объект с pk=action.target_id, например Image.objects.get(pk=6).
    # При присваивании action.target = image Django заполняет оба поля:
    # target_ct — тип модели Image, target_id — image.pk.
    # action.save() затем сохраняет эту пару в БД.
    # При target=None оба поля могут быть NULL, например у события регистрации.
    # GenericForeignKey не создаёт ограничение внешнего ключа на целевой объект.
    # Если объект удалён, при новом чтении target вернёт None, хотя пара id может остаться.
    target = GenericForeignKey('target_ct', 'target_id')

    class Meta:
        indexes = [
            models.Index(fields=['-created']),
            # Ускоряет поиск событий конкретного объекта по типу модели и его ключу.
            models.Index(fields=['target_ct', 'target_id'])
        ]
        ordering = ['-created']
