import json

from asgiref.sync import async_to_sync
from channels.generic.websocket import WebsocketConsumer
from django.utils.text import slugify

from chat.models import Message, Room


class ChatConsumer(WebsocketConsumer):
    def connect(self):
        self.room_name = self.scope["url_route"]["kwargs"]["name"]
        slug = slugify(self.room_name)

        if not slug or len(slug) > 90:
            self.close()
            return

        self.room_group_name = f"chat_{slug}"
        self.room = Room.objects.filter(name=self.room_name).first()
        if self.room is None:
            self.close()
            return

        user = self.scope.get("user")
        self.username = user.username if (user and user.is_authenticated) else "Гость"
        self.avatar = ""
        if user and user.is_authenticated:
            profile = getattr(user, "profile", None)
            if profile and profile.avatar:
                self.avatar = profile.avatar.url

        async_to_sync(self.channel_layer.group_add)(
            self.room_group_name, self.channel_name
        )
        self.accept()

    def disconnect(self, close_code):
        if hasattr(self, "room_group_name"):
            async_to_sync(self.channel_layer.group_discard)(
                self.room_group_name, self.channel_name
            )

    def receive(self, text_data):
        data = json.loads(text_data)
        msg = (data.get("message") or "").strip()
        cid = data.get("client_id")
        if not msg:
            return

        room_obj, _ = Room.objects.get_or_create(name=self.room_name)
        user = self.scope.get("user")
        author = user if (user and user.is_authenticated) else None

        saved = Message.objects.create(
            room=room_obj,
            author=author,
            text=msg,
        )

        # avatar — из self, а не заново
        async_to_sync(self.channel_layer.group_send)(
            self.room_group_name,
            {
                "type": "chat.message",
                "message": saved.text,
                "client_id": cid,
                "user": saved.author.username if saved.author else "Гость",
                "avatar": self.avatar,
                "time": saved.created_at.strftime("%H:%M"),
            },
        )

    def chat_message(self, event):
        self.send(text_data=json.dumps({
            "message": event["message"],
            "client_id": event.get("client_id"),
            "user": event.get("user"),
            "avatar": event.get("avatar"),
            "time": event.get("time"),
        }))