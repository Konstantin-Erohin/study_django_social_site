from django.contrib.auth import authenticate, login, get_user_model
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, get_object_or_404
from django.contrib import messages # Для всплывающих информационных сообщений
from django.views.decorators.http import require_POST

from .forms import LoginForm, UserRegistrationForm, UserEditForm, ProfileEditForm
from .models import Profile, Contact
from actions.utils import create_action
from actions.models import Action

# Create your views here.
def user_login(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            user = authenticate(
                request,
                username=cd['username'],
                password=cd['password']
            )
            if user is not None:
                if user.is_active:
                    login(request, user)
                    return HttpResponse('Authenticated successfully')
                else:
                    return HttpResponse('Disabled account')
            else:
                return HttpResponse('Invalid login')
    else:
        form = LoginForm()
    return render(
        request,
        'account/login.html',
        {'form': form}
    )


# Проверяет request.user.is_authenticated.
# Django определяет пользователя по данным сессии до вызова представления.
# Если пользователь не вошёл, отправляем его на страницу входа.
# В next сохраняется адрес страницы, которую он хотел открыть.
# Например: /account/login/?next=/account/
# Т.е. именно login_required добавляет next и записывает туда url.
@login_required
def dashboard(request):
    # По умолчанию показать все действия
    actions = Action.objects.exclude(user=request.user)
    # Выбираем только id пользователей, на которых подписан текущий пользователь.
    # flat=True даёт QuerySet значений [2, 5] вместо кортежей [(2,), (5,)].
    # Этот параметр допустим при выборе одного поля.
    following_ids = request.user.following.values_list('id', flat=True)
    if following_ids:
        # Если пользователь подписан на других то извлечь только их действия
        actions = actions.filter(user_id__in=following_ids)
    # actions = actions[:10]
    # Шаблон ленты читает action.user, action.user.profile и action.target.
    # Без предварительной загрузки эти обращения могут вызывать отдельные запросы
    # для каждого события: один запрос списка и много запросов связанных объектов (N+1).
    # select_related использует SQL JOIN: вместе с Action одним запросом загружаются
    # автор (ForeignKey user) и его профиль (обратная связь OneToOne).
    # user__profile означает переход Action -> User -> Profile.
    # prefetch_related('target') загружает цели событий отдельными запросами
    # и связывает их с Action в памяти Python. Здесь target — GenericForeignKey:
    # цели группируются по модели, например Image и User, и загружаются группами.
    # Поэтому запросы нужны для типов целей, а не для каждой отдельной записи.
    # Если ContentType ещё не закешированы, для них тоже могут понадобиться запросы.
    # При отображении шаблона повторные обращения к этим связям используют кеш.
    # [:10] ограничивает выборку событиями первой десятки, до загрузки их связей.
    actions = actions.select_related(
        'user', 'user__profile'
    ).prefetch_related('target')[:10]
    return render(
        request,
        'account/dashboard.html',
        {'section': 'dashboard', 'actions': actions}
    )


def register(request):
    if request.method == 'POST':
        user_form = UserRegistrationForm(request.POST)
        if user_form.is_valid():
            # Создать новый объект пользователя,
            # но пока не сохранять его
            new_user = user_form.save(commit=False)
            # Установить выбранный пароль. set_password хэширует пароль
            # перед его сохранением в БД.
            new_user.set_password(
                user_form.cleaned_data['password']
            )
            # Сохранить объект User
            new_user.save()
            # Создать профиль пользователя
            Profile.objects.create(user=new_user)
            create_action(new_user, 'has created an account')
            return render(
                request,
                'account/register_done.html',
                {'new_user': new_user}
            )
    else:
        user_form = UserRegistrationForm()
    return render(
        request,
        'account/register.html',
        {'user_form': user_form}
    )


@login_required
def edit(request):
    if request.method == 'POST':
        # instance указывает на запись пользователя, которую нужно обновить.
        # Обе формы получают одинаковый request.POST, но каждая
        # выбирает из него только свои поля
        user_form = UserEditForm(
            instance=request.user, # user в request автоматически передаёт AuthenticationMiddleware
            data=request.POST
        )
        profile_form = ProfileEditForm(
            instance=request.user.profile,
            data=request.POST,
            files=request.FILES
        )
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            # Добавляем одноразовое сообщение. Оно станет доступно
            # в шаблоне через messages, а его уровень задаст CSS-класс success.
            messages.success(
                request,
                'Profile updated successfully'
            )
        else:
            # Общее уведомление об ошибке.
            # Подробные ошибки полей находятся в самих формах.
            messages.error(request, 'Error updating your profile')
    else:
        user_form = UserEditForm(instance=request.user)
        profile_form = ProfileEditForm(instance=request.user.profile)
    return render (
        request,
        'account/edit.html',
        {
            'user_form': user_form,
            'profile_form': profile_form
        }
    )


User = get_user_model()

# Представление user_list получает всех активных пользователей
@login_required
def user_list(request):
    users = User.objects.filter(is_active=True)
    return render(
        request,
        'account/user/list.html',
        {
            'section': 'people',
            'users': users
        }
    )


# Представление user_detail возвращает подробную информацию о пользователе
@login_required
def user_detail(request, username):
    user = get_object_or_404(User, username=username, is_active=True)
    # user — пользователь, чью страницу открыли по username из URL.
    # request.user — пользователь, который сейчас вошёл на сайт.
    # Например: user — Антонио, request.user — Палома.
    return render(
        request,
        'account/user/detail.html',
        {
            'section': 'people',
            'user': user
        }
    )


@require_POST
@login_required
def user_follow(request):
    # id приходит из data-id кнопки через JavaScript и FormData.
    # Это идентификатор пользователя, на которого подписываются.
    user_id = request.POST.get('id')
    action = request.POST.get('action')
    if user_id and action:
        try:
            user = User.objects.get(id=user_id)
            if action == 'follow':
                # user найден в БД по полученному user_id.
                # request.user определён AuthenticationMiddleware по сессии.
                # Его идентификатор JavaScript отдельно не передаёт.
                Contact.objects.get_or_create(
                    user_from=request.user, # Кто подписывается
                    user_to=user # На кого подписывается
                )
                create_action(request.user, 'is following', user)
            else:
                Contact.objects.filter(
                    user_from=request.user,
                    user_to=user
                ).delete()
            return JsonResponse({'status':'ok'})
        except User.DoesNotExist:
            return JsonResponse({'status':'error'})
    return JsonResponse({'status':'error'})