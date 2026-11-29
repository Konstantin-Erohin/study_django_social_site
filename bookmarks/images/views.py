from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from .forms import ImageCreateForm
from .models import Image

# Create your views here.
# Добавление изображение в bookmarklet
@login_required
def image_created(request):
    if request.method == 'POST':
        # Форма отправлена
        form = ImageCreateForm(data=request.POST)
        if form.is_valid():
            # Данные в форме валидны
            cd = form.cleaned_data
            new_image = form.save(commit=False)
            # Назначить текущего пользователя элементу
            new_image.user = request.user
            new_image.save()
            # В image_created сообщение только добавляется. Поскольку возвращается редирект, 
            # шаблон там не отображается и сообщение ещё не прочитано. На странице base.html 
            # перебирает messages и выводит текст. После этого Django убирает сообщение из 
            # хранилища, но уже показанный HTML остаётся на экране.
            messages.success(request, 'Image addded successfully')
            # Перенаправить к представлению детальной
            # информации о только что созданном элемента
            return redirect(new_image.get_absolute_url())
    else:
        # request.GET содержит параметры из адреса. Например: /images/create/?title=Cat&url=https://example.com/cat.jpg
        # Форма получает title и url из этих параметров.
        form = ImageCreateForm(data=request.GET)
    return render(
        request,
        'images/image/create.html',
        {
            'section': 'images',
            'form': form
        }
    )


# Сюда редиректит после добавления изображения в bookmarklet
def image_detail(request, id, slug):
    image = get_object_or_404(Image, id=id, slug=slug) # Image это модель, в которой искать
    return render(
        request,
        'images/image/detail.html',
        {
            'section': 'images',
            'image': image
        }
    )


# Поставить лайк на картинку или убрать его.
@login_required
@require_POST # Разрешается только метод POST
def image_like(request):
    # Эти параметры отправляет JavaScript из detail.html через FormData.
    # id берётся из data-id кнопки, action — из data-action.
    image_id = request.POST.get('id')
    action = request.POST.get('action')
    if image_id and action:
        try:
            image = Image.objects.get(id=image_id)
            if action == 'like':
                # Если такой user уже есть, то ничего не произойдёт
                image.users_like.add(request.user)
            else:
                # Если такой user уже удалён, то ничего не произойдёт
                image.users_like.remove(request.user)
            # Ответ получит fetch() в detail.html.
            # status='ok' разрешает JavaScript обновить кнопку и счётчик.
            return JsonResponse({'status': 'ok'})
        except Image.DoesNotExist:
            pass
    # JavaScript получит status='error', если данных нет или изображение не найдено.
    return JsonResponse({'status': 'error'})