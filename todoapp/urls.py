from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("<int:task_id>/", views.detail, name="detail"),
    path("<int:task_id>/change_status/", views.change_status, name="change_status"),
    path("<int:task_id>/delete/", views.delete, name="delete"),
    path("new_task/", views.new_task, name="new_task"),
    path("new_user/", views.new_user, name="new_user"),
    path("search/", views.search, name="search")
]