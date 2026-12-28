"""Админка пользователя."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _

from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Штатная админка auth + наши поля bio и avatar."""
    fieldsets = tuple(BaseUserAdmin.fieldsets or ()) + (
        (_("Профиль"), {"fields": ("bio", "avatar")}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        (_("Профиль"), {"fields": ("email",)}),
    )

    list_display = ("id", "username", "email", "is_active", "is_staff", "date_joined")
    list_filter = ("is_active", "is_staff", "is_superuser")
    search_fields = ("username", "email")
    ordering = ("-date_joined",)
