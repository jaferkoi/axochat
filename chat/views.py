import re
import json

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages

from chat.models import Room


def chat_list(request):
    """Страница со списком комнат и кнопкой «Создать»"""
    if not request.user.is_authenticated:
        return redirect("users:login")

    room_name = (request.GET.get("room") or "").strip()
    if room_name:
        return redirect("chat:room", name=room_name)

    rooms = Room.objects.all().order_by("-id")[:10]
    return render(request, "chat/index.html", {"rooms": rooms})


@login_required
def create_room(request):
    if request.method == "POST":
        name = (request.POST.get("name") or "").strip()
        if not name:
            messages.error(request, "Название комнаты не может быть пустым.")
            return redirect("chat:chat_list")

        # только латиница, цифры, дефис и подчёркивание — иначе Channels не примет имя группы
        if not re.fullmatch(r"[a-zA-Z0-9_-]{1,50}", name):
            messages.error(
                request,
                "Название комнаты: латинские буквы, цифры, дефис и подчёркивание, до 50 символов."
            )
            return redirect("chat:chat_list")

        try:
            room, created = Room.objects.get_or_create(name=name)
        except Exception:
            messages.error(request, "Не удалось создать комнату. Попробуйте другое название.")
            return redirect("chat:chat_list")

        if created:
            messages.success(request, f"Комната «{name}» создана!")
        else:
            messages.warning(request, f"Комната «{name}» уже существует.")
        return redirect("chat:room", name=name)

    return redirect("chat:chat_list")


@login_required
def room(request, name):
    try:
        room = Room.objects.get(name=name)
    except Room.DoesNotExist:
        messages.error(
            request,
            f"Комната «{name}» не найдена. Создайте её с помощью кнопки «Создать комнату»."
        )
        return redirect("chat:chat_list")

    history = (
        room.messages
        .select_related("author")
        .order_by("created_at")[:50]
    )
    history_data = []
    for msg in history:
        profile = getattr(msg.author, "profile", None) if msg.author else None
        avatar = profile.avatar.url if profile and profile.avatar else ""
        history_data.append({
            "text": msg.text,
            "user": msg.author.username if msg.author else "Гость",
            "avatar": avatar,
            "is_own": msg.author_id == request.user.id if msg.author else False,
        })

    return render(request, "chat/room.html", {
        "name": name,
        "room": room,
        "history": history,
        "history_json": json.dumps(history_data, ensure_ascii=False),
    })
