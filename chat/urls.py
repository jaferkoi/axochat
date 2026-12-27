from django.urls import path
from . import views

app_name = "chat"

urlpatterns = [
    path("", views.chat_list, name="chat_list"),
    path("create/", views.create_room, name="create_room"),
    path("<str:name>/", views.room, name="room"),
]
