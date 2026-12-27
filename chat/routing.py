from django.urls import path

from chat.consumers import ChatConsumer

ws_urlpatterns = [
    path("ws/chat/<str:name>/", ChatConsumer.as_asgi()),
]
