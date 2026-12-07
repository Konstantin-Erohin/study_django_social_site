from django.db import models
from django.conf import settings
from django.contrib.auth import get_user_model

# Create your models here.

# Модель Profile хранит дополнительные сведения о пользователе — дату рождения и фотографию
# В проекте профиль автоматически создаётся двумя способами.
# 1. При регистрации в register() через Profile.objects.create(user=new_user).
# 2. При входе через Google в шаге pipeline create_profile() через
#    Profile.objects.get_or_create(user=user), если профиля ещё нет.
# В обоих случаях заполняется связь user, а id назначается автоматически.
# date_of_birth остаётся NULL, photo — пустым. Данные Google в эти поля
# текущий код не переносит. Пользователь заполняет их при редактировании профиля.
# Если get_or_create() находит существующий профиль, его данные сохраняются.
class Profile(models.Model):
    # Связывает профиль с одним пользователем.
    # У каждого пользователя может быть максимум один профиль.
    #
    # profile.user — получить пользователя, связанного с профилем.
    # user.profile — получить профиль, связанный с пользователем.
    # Обратное имя "profile" Django берёт из названия класса Profile.
    
    # OneToOneField означает, что каждый профиль связан с одним пользователем,
    # а у пользователя может быть максимум один такой профиль
    user = models.OneToOneField(
        # settings.AUTH_USER_MODEL указывает, какую модель пользователя использует проект.
        # По умолчанию это встроенная auth.User
        settings.AUTH_USER_MODEL,
        # on_delete=models.CASCADE означает, что при удалении пользователя Django удалит
        # и связанный профиль. Удаление самого профиля оставит пользователя
        on_delete=models.CASCADE
    )
    # blank=True разрешает оставить поле пустым в форме.
    # null=True разрешает хранить в БД NULL, когда дата не указана
    date_of_birth = models.DateField(blank=True, null=True)
    photo = models.ImageField(
        upload_to='users/%Y/%m/%d', # Каталог для сохранения изображения
        blank=True
    )

    def __str__(self):
        return f'Profile of {self.user.username}'


# Один объект Contact — одна направленная подписка.
# Например, user_from=Костя и user_to=Антон означает, что Костя подписан на Антона.
# В БД хранятся идентификаторы обоих пользователей и дата создания подписки.
class Contact(models.Model):
    # Кто подписывается. user.rel_from_set.all() возвращает объекты Contact
    # для исходящих подписок этого пользователя, включая дату каждой подписки.
    user_from = models.ForeignKey(
        'auth.User',
        related_name='rel_from_set',
        on_delete=models.CASCADE
    )
    # На кого подписываются. user.rel_to_set.all() возвращает объекты Contact
    # для входящих подписок на этого пользователя.
    user_to = models.ForeignKey(
        'auth.User',
        related_name='rel_to_set',
        on_delete=models.CASCADE
    )
    created = models.DateTimeField(auto_now_add=True) # created будет автоматически заполняться при создании

    class Meta:
        indexes = [
            models.Index(fields=['-created']),
        ]
        ordering = ['-created']

    def __str__(self):
        return f'{self.user_from} follows {self.user_to}'


# Добавить новое поле в User динамически
# Получаем класс модели пользователя. add_to_class() добавляет ему поле
# following при загрузке этого модуля, словно оно объявлено внутри класса User.
user_model = get_user_model()
user_model.add_to_class(
    'following',
    models.ManyToManyField(
        # Пользователь связан с другими пользователями той же модели.
        'self',
        # Связи хранятся в нашей таблице Contact. Отдельная автоматическая
        # таблица подписок и столбец following в таблице пользователей не нужны.
        # По порядку внешних ключей Contact Django определяет направление
        # от user_from к user_to.
        # kostya.following.all() находит Contact с user_from=Костя
        # и возвращает пользователей из user_to, например Антона и Машу (как QuerySet).
        through=Contact,
        # Обратное обращение возвращает пользователей, подписанных на данного.
        # anton.followers.all() находит Contact с user_to=Антон
        # и возвращает пользователей из user_from.
        # following/followers возвращают пользователей, а rel_from_set/
        # rel_to_set — сами записи Contact с дополнительным полем created.
        related_name='followers',
        # Подписка Костя - Антон не создаёт подписку Антон - Костя.
        # Для обратной подписки нужна отдельная запись Contact.
        symmetrical=False
    )
)
