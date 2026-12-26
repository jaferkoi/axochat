from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError


class CustomUser(AbstractUser):
    username = models.CharField(
        max_length=50,
        verbose_name="имя пользователя",
        unique=True,
    )
    email = models.EmailField(
        unique=True,
        verbose_name="почта",
    )

    def clean(self):
        super().clean()
        if self.email:
            qs = (
                type(self)
                .objects.filter(email__iexact=self.email)
                .exclude(pk=self.pk)
            )
            if qs.exists():
                raise ValidationError(
                    {"email": "Пользователь с такой почтой уже существует."},
                )

    class Meta(AbstractUser.Meta):
        constraints = [
            models.UniqueConstraint(
                fields=["email"],
                condition=~models.Q(email=""),
                name="unique_nonempty_email",
            ),
        ]
        verbose_name = "пользователь"
        verbose_name_plural = "пользователи"

    def __str__(self):
        return f"Юзернейм: {self.username}, почта: {self.email}"


class Profile(models.Model):
    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    bio = models.CharField(
        max_length=150,
        blank=True,
        default="Пользоователь поленился написать о себе :<",
        verbose_name="о себе",
    )
    avatar = models.ImageField(
        upload_to="avatars/",
        blank=True,
        null=True,
        verbose_name="аватар",
    )

    class Meta:
        verbose_name = "профиль"
        verbose_name_plural = "профили"

    def __str__(self):
        return f"{self.user.username}'s profile"

    @property
    def username(self):
        return self.user.username

    @property
    def email(self):
        return self.user.email
