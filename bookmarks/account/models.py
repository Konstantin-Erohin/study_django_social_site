from django.db import models
from django.conf import settings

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
