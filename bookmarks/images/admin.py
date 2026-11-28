from django.contrib import admin
from .models import Image

# Register your models here.
@admin.register(Image)
class ImageAdmin(admin.ModelAdmin):
    # на странице просмотра в админке я увижу только эти поля, но когда 
    # буду создавать или редактировать новый Image, то буду видеть все поля.
    list_display = ['title', 'slug', 'image', 'created']
    # Справа на странице появится фильтр по этому полю.
    list_filter = ['created']