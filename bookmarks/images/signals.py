from django.db.models.signals import m2m_changed
from django.dispatch import receiver
from .models import Image

# При импорте регистрируем обработчик add(), remove() и clear() связи лайков.
# .through — модель таблицы с парами image_id/user_id, автоматически созданная Django.
# Именно она отправляет m2m_changed, поэтому sender указывает на неё, а не на Image.
@receiver(m2m_changed, sender=Image.users_like.through)
def users_like_changed(sender, instance, **kwargs):
    # Django передаёт sender — модель связи, instance — изменяемое изображение.
    # kwargs содержит action (pre/post_add, pre/post_remove, pre/post_clear),
    # reverse (обратная связь), model (класс связанных объектов), pk_set (их ключи,
    # при clear — None), using (база данных) и signal (объект сигнала).
    #
    # Вызов синхронный, до и после изменения. Сейчас считаем на обоих этапах;
    # для пересчёта после изменения достаточно post_add/post_remove/post_clear.
    # Код рассчитан на image.users_like. Через user.images_liked instance будет User,
    # и потребуется другая обработка. Старые счётчики заполняются отдельно в shell.

    # Пересчитываем лайки и сохраняем число в БД.
    instance.total_likes = instance.users_like.count()
    # save() не меняет связь лайков, поэтому повторно этот сигнал не запускает.
    instance.save()
