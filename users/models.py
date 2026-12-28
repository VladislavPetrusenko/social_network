"""Модель пользователя и её менеджер."""

from __future__ import annotations

from typing import Any

from django.contrib.auth.models import AbstractUser, UserManager as DjangoUserManager
from django.db import models

class UserManager(DjangoUserManager):
    """
    Менеджер пользователей.
    Отличается от стандартного тем, что email обязателен:
    в AbstractUser он опциональный, а по ТЗ — обязательный и уникальный.
    """
    def create_user(
            self,
            username: str,
            email: str | None = None,
            password: str | None = None,
            **extra_fields: Any
    ) -> User:
        """Создать обычного пользователя (is_staff=is_superuser=False)."""
        if not email:
            raise ValueError("Email обязателен для создания пользователя")
        
        # normalize_email приводит домен к нижнему регистру: Vlad@Mail.RU -> Vlad@mail.ru
        email = self.normalize_email(email)
        # Родитель нормализует username, хеширует пароль через make_password и сохраняет объект.
        # Сырой пароль в БД не попадает никогда.
        return super().create_user(username, email, password, **extra_fields)

    def create_superuser(
            self,
            username: str,
            email: str | None = None,
            password: str | None = None,
            **extra_fields: Any
    ) -> User:
        """Создать суперпользователя для /admin/."""
        # setdefault — не затираем явно переданные значения, чтобы проверить их ниже.
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is False:
            raise ValueError("Суперпользователь должен иметь is_staff=True")
        if extra_fields.get("is_superuser") is False:
            raise ValueError("Суперпользователь должен иметь is_superuser=True")

        # Вызываем свой create_user, а не super() — чтобы проверка email не потерялась.
        return self.create_user(username, email, password, **extra_fields)


class User(AbstractUser):
    """
    Пользователь соцсети.
    Из AbstractUser достаём username, password, is_active (мягкое удаление по ТЗ),
    is_staff, last_login, date_joined, группы и права.
    """
    email = models.EmailField(
        "email",
        unique=True,
        error_messages={"unique": "Пользователь с таким email уже существует."}
    )
    bio = models.TextField("О себе", blank=True, default="")
    avatar = models.ImageField("Аватар", upload_to="avatars/", blank=True, null=True)

    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = ["email"]

    objects = UserManager()

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
        ordering = ("-date_joined",)

    def __str__(self) -> str:
        return self.username
    