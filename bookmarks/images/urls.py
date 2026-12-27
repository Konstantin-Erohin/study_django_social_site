from django.urls import path
from . import views

# app_name = 'images' задаёт пространство имён маршрутов приложения. 
# Оно позволяет обращаться к маршруту через сочетание имени приложения и имени маршрута:
# {% url 'images:create' %}
app_name = 'images'

urlpatterns = [
    path('create/', views.image_created, name='create'),
    path(
        'detail/<int:id>/<slug:slug>/',
        views.image_detail,
        name='detail'
    ),
    path('like/', views.image_like, name='like'),
    path('', views.image_list, name='list'),
    path('ranking/', views.image_ranking, name='ranking'),
]
