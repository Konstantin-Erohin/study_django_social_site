from django.db import models
from django.conf import settings
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType

# Create your models here.

# Модель Action используется для хранения действий пользователя.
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
    target_ct = models.ForeignKey(
        ContentType,
        blank=True,
        null=True,
        related_name='target_obj',
        on_delete=models.CASCADE
    )
    # target_id для хранения первичного ключа связанного объекта
    target_id = models.PositiveIntegerField(null=True, blank=True)
    # target - поле GenericForeignKey для связанного объекта на основе комбинации двух
    # предыдущих полей. Не будет создано в БД, в отличие от target_ct и target_id.
    target = GenericForeignKey('target_ct', 'target_id')

    class Meta:
        indexes = [
            models.Index(fields=['-created']),
            models.Index(fields=['target_ct', 'target_id'])
        ]
        ordering = ['-created']