from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.models import User # То же самое, что и get_user_model()

from .models import Profile

class LoginForm(forms.Form):
    username = forms.CharField()
    password = forms.CharField(widget=forms.PasswordInput)


class UserRegistrationForm(forms.ModelForm):
    # password2 — имя поля в Python и в отправляемых данных, а Repeat password - его подпись на странице.
    # Без label Django автоматически сформирует подпись из имени поля, и получится Password2.
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput
    )
    password2 = forms.CharField(
        label='Repeat password',
        widget=forms.PasswordInput
    )

    # Класс Meta задаёт, с какой моделью связана форма и какие её поля нужно включить.
    class Meta:
        # model = User # В книге так, но видимо это опечатка, надо через get_user_model
        model = get_user_model()
        # fields выбирает поля модели и задаёт порядок их отображения. Cначала имя пользователя, затем имя и email.
        # Поля password и password2 появятся в форме дополнительно, потому что они объявлены явно выше.
        fields = ['username', 'first_name', 'email']

    # Django автоматически вызывает методы с именем clean_имя_поля при проверке формы
    # через form.is_valid().Поэтому clean_password2() относится к полю password2
    def clean_password2(self):
        # cleaned_data это словарь проверенных и преобразованных значений полей формы.
        # Его Django заполняет во время form.is_valid().
        cd = self.cleaned_data
        if cd['password'] != cd['password2']:
            # Если значения отличаются, метод сообщает Django об ошибке.
            # Django связывает её с полем password2, а form.is_valid() возвращает False.
            # Текст ошибки покажется на странице.
            raise forms.ValidationError('Passwords don\'t match.')
        # Если пароли совпадают, метод возвращает проверенное значение.
        # Django записывает его обратно в cleaned_data['password2'].
        # Возвращать значение обязательно, иначе метод вернёт None.
        return cd['password2']

    # Валидация поля эл. почты, которая не позваоляет пользователям регистрироваться с
    # уже существующим адресом эл. почты.
    def clean_email(self):
        data = self.cleaned_data['email']
        # Формируем объект QuerySet, чтобы сверяться нет ли существующих пользователей
        # с одинаковым адресом электронной почты. Метод exists() возвращает True, если
        # объект содержит какие-либо результаты, и False в противном случае.
        if User.objects.filter(email=data).exists():
            raise forms.ValidationError('Email alreay in use.')
        return data



# UserEditForm позволит пользователям редактировать своё имя, фамилию и адрес эл. почты, которые
# являются атрибутами встроенной в Django модели User.
class UserEditForm(forms.ModelForm):
    class Meta:
        # model = User
        model = get_user_model()
        # Берёт 'first_name', 'last_name', 'email' из модели пользователя и добавляет в форму.
        fields = ['first_name', 'last_name', 'email']

    # Валидация email, чтобы пользователи не могли изменять свой существующий email на
    # email другого пользователя.
    def clean_email(self):
        data = self.cleaned_data['email']
        # Исключить текущего пользователя и вернуть пользователей с email=data. Исключить
        # текущего пользователя нужно, чтобы он мог отредактировать свой же профиль.
        # В def edit(request): мы создаём форму и указываем пользователя:
        # user_form = UserEditForm(instance=request.user, data=request.POST)
        qs = User.objects.exclude(id=self.instance.id).filter(email=data)
        if qs.exists():
            raise forms.ValidationError('Email already in use.')
        return data


# ProfileEditForm позволит пользователям редактировать свои данные профиля, сохранённые в
# конкретно-прикладной модели Profile. Пользователи смогут редактировать дату своего рождения
# и закачивать изображение на веб-сайт в качестве фотоснимка профиля.
class ProfileEditForm(forms.ModelForm):
    class Meta:
        model = Profile
        # Берёт 'date_of_birth', 'photo' из модели профиля и добавляет в форму
        fields = ['date_of_birth', 'photo']