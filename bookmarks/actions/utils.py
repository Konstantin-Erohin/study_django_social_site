import datetime

from django.contrib.contenttypes.models import ContentType
from django.utils import timezone
from .models import Action

# create_action позволяет создавать действия, опционально вкллючающие target
# target — уже существующий объект модели, например image или пользователь.
# Вызывающий код передаёт объект, а GenericForeignKey сам определяет его тип и ключ.
def create_action(user, verb, target=None):
    # Проверить, не было ли каких-либо аналогичных
    # действий, совершённых за последнюю минуту
    now = timezone.now()
    last_minute = now - datetime.timedelta(seconds=60)
    similar_actions = Action.objects.filter(
        user_id=user.id,
        verb=verb,
        created__gte=last_minute
    )
    if target:
        # Получаем запись ContentType по классу переданного объекта.
        # Для image это тип images.Image, для пользователя — auth.User.
        target_ct = ContentType.objects.get_for_model(target)
        # Ищем повтор именно для этого объекта. Проверяем оба поля,
        # чтобы не спутать картинку №6 с пользователем №6.
        similar_actions = similar_actions.filter(
            target_ct=target_ct,
            target_id=target.id
        )
    if not similar_actions:
        # Никаких существующих действий не найдено
        # Присваивание target заполняет target_ct и target_id внутри Action.
        # Например, create_action(user, 'likes', image) сохранит автора события,
        # глагол likes, тип модели Image и первичный ключ выбранной картинки.
        action = Action(user=user, verb=verb, target=target)
        action.save()
        # Событие создано. False ниже означает, что похожее уже было за последнюю минуту.
        return True
    return False
