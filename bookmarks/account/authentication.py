from django.contrib.auth.models import User

from account.models import Profile # Для содздания профиля пользователю при логине через Google

class EmailAuthBackend:
    '''
    Аутентифицировать посредством адреса электронной почты.
    '''
    def authenticate(self, request, username=None, password=None):
        try:
            user = User.objects.get(email=username)
            if user.check_password(password):
                return user
            return None
        except (User.DoesNotExist, User.MultipleObjectsReturned):
            return None


    def get_user(self, user_id):
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None


def create_profile(backend, user, *args, **kwargs):
    '''
    Создать профиль пользователю для социальной аутентификации.
    backend - бэкенд социальной аутентификации, используемый для аутентификации пользователй.
    Я добавлял бэкенды социальной аутентификации через AUTHENTICATION_BACKENDS в settings.py
    В теле этой backend не используется.
    *args и **kwargs принимают дополнительные аргументы, которые может передать библиотека.
    '''
    Profile.objects.get_or_create(user=user)