import importlib

from django.apps import AppConfig


class UsersConfig(AppConfig):
    name = "users"
    verbose_name = "пользователь"

    def ready(self):
        importlib.__import__("users.signals")
