from django.db import models

from users.models import CustomUser


class Room(models.Model):
    name = models.CharField(max_length=50, verbose_name="имя комнаты")
    participants = models.ManyToManyField(
        CustomUser,
        related_name="rooms",
        blank=True,
    )

    class Meta:
        verbose_name = "комната"
        verbose_name_plural = "комнаты"

    def __str__(self):
        return self.name


class Message(models.Model):
    room = models.ForeignKey(
        Room,
        on_delete=models.CASCADE,
        related_name="messages",
    )
    author = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name="messages",
    )
    text = models.CharField(
        verbose_name="текст",
        max_length=200,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
