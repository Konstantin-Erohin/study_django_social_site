from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404

from .forms import ImageCreateForm
from .models import Image

# Create your views here.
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