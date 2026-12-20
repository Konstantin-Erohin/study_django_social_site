from django.db import models
from django.conf import settings
from django.utils.text import slugify # Для переопределения метода save() модели Image
from django.urls import reverse # Для определения URL

# Create your models here.
class Image(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, # Стандартная модель пользователя в Django
        related_name='images_created', # Имя для обращения в обратную сторону — от пользователя к его изображениям
        on_delete=models.CASCADE
    )
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, blank=True)
    url = models.URLField(max_length=2000) # Хранит url картинки из интернета, например https://example.com/photos/cat.jpg

    # В БД хранится относительный путь к скачанному файлу.
    # Сам файл сохраняется в хранилище, локально — внутри MEDIA_ROOT.
    # upload_to задаёт подпапку с датой сохранения.
    # obj.image.name — относительный путь, например images/2026/12/05/cat.jpg.
    # obj.image.url — адрес файла для браузера, формируемый хранилищем.
    # При локальном хранении он использует MEDIA_URL и будет примерно таким:
    # /media/images/2026/12/05/cat.jpg
    image = models.ImageField(upload_to='images/%Y/%m/%d')

    description = models.TextField(blank=True)
    created = models.DateField(auto_now_add=True) # Установит текущую дату и время автоматически при создании

    # Поли для хранения данных о пользователях, которым понравилось изображение. Связь "многие ко многим", т.к.
    # пользователю может нравиться несколько изображений и каждое изображение может нравится нескольким пользователям.
    # При определении поля ManyToManyField Django создаёт промежуточную таблицу соединения, используя первичные
    # ключи обоих моделей.
    users_like = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='images_liked',
        blank=True
    )
    total_likes = models.PositiveIntegerField(default=0)

    # Говорим django чтобы он по-умолчанию делал select с desk, 
    # а чтобы это быстрее работало создаём индекс
    class Meta:
        # Индекс БД в убывающем порядке по полю created
        indexes = [
            models.Index(fields=['-created']),
            models.Index(fields=['-total_likes']),
        ]
        # Атрибут, чтобы django сортировал результат в убывающем порядке
        ordering = ['-created']

    def __str__(self):
        return self.title

    # Переопределение метода save(), чтобы автоматически генерировать поля slug на основе поля title.
    def save(self, *args, **kwargs):
        # Если при сохранении объекта Image поле slug является пустым, то slug генерируется автоматически.
        if not self.slug:
            self.slug = slugify(self.title)
        # Родительский save() сохраняет объект в БД. Без super().save(...) значение slug изменилось бы 
        # только в объекте Python, а запись в БД не сохранилась бы.
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("images:detail", args=[self.id, self.slug])
    