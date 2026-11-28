import requests

from django import forms
from django.core.files.base import ContentFile
from django.utils.text import slugify

from .models import Image

class ImageCreateForm(forms.ModelForm):
    class Meta:
        model = Image
        # В форме определили только эти поля. Пользователи не будут вводить URL-адрес
        # изображения прямо в форму. Вместо этог мы предоставим им инструмент JavaScript.
        fields = ['title', 'url', 'description']
        # Переопределение стандартного виджета поля url, чтобы использовать виджет Hidden-Input,
        # чтобы скрыть поля url для пользователя. Пользователь не увидит поле url на странице,
        # но его значение будет отправляться вместе с формой.
        widgets = {
            'url': forms.HiddenInput,
        }

    def clean_url(self):
        url = self.cleaned_data['url']
        valid_extensions = ['jpg', 'jpeg', 'png']
        # ['https://example.com/photo', 'JPG']
        # rsplit() разделяет строку справа. '.' — разделитель, а 1 означает "разделить только один раз", 
        # поэтому используется последняя точка.
        # [1] берёт второй элемент списка 'JPG' и затем он делается маленьким.
        extension = url.rsplit('.', 1)[1].lower()
        if extension not in valid_extensions:
            raise forms.ValidationError(
                'The given URL does not match valid image extensions.'
            )
        return url

    def save(self, force_insert=False,
             force_update=False,
             commit=True):
        # Вызывается стандартный save() родительского ModelForm. Он создаёт объект 
        # модели Image и заполняет его полями формы — title, url, description.
        # commit=False откладывает запись в БД. Пока image — подготовленный объект Python
        image = super().save(commit=False)
        # Получаю url и формирую имя файла из поля title + расширение
        image_url = self.cleaned_data['url']
        name = slugify(image.title)
        extension = image_url.rsplit('.', 1)[1].lower()
        image_name = f'{name}.{extension}'
        # Скачивание файла. Его содержимое в виде байтов находится в response.content
        response = requests.get(image_url)
        # Здесь два разных image:
        # image - объект модели Image, который я получил здесь image = super().save(commit=False)
        # image.image - файловое поле этого объекта. В models.py это image = models.ImageField()
        image.image.save(
            image_name, # Под каким именем сохранить
            # ContentFile оборачивает скачанные байты в объект файла, с которым умеет работать Django
            ContentFile(response.content), # Какие байты записать
            # Метод файлового поля .save() записывает файл в хранилище с учётом upload_to и устанавливает 
            # путь в поле объекта. Аргумент save=False откладывает сохранение самой записи модели в БД.
            save=False # Пока не сохранять запись модели в БД
        )
        
        if commit:
            # Создать уже запись в БД для объекта Image
            image.save()
        # return image возвращает подготовленный объект модели тому коду, который вызвал form.save()
        return image