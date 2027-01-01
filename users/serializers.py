"""Сериализаторы: регистрация, выход, короткое представление пользователя."""

from typing import Any

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User

class UserSerializer(serializers.ModelSerializer):
    """Только чтение. На этапе 4 расширим bio/аватаром и публичным профилем."""
    class Meta:
        model = User
        fields = ("id", "username", "email")
        read_only_fields = fields


class RegisterSerializer(serializers.ModelSerializer):
    """Регистрация: username + email + пароль с подтверждением."""
    password = serializers.CharField(
        write_only=True,
        min_length=8,
        trim_whitespace=False,
        style={"input_type": "password"}
    )
    password_confirm = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
        style={"input_type": "password"}
    )

    class Meta:
        model = User
        fields = ("id", "username", "email", "password", "password_confirm")
        read_only_fields = ("id",)

    def to_internal_value(self, data: Any) -> dict[str, Any]:
        """
        Нормализуем email ДО валидации.
        Важно: UniqueValidator отрабатывает раньше метода validate_email,
        поэтому нормализация там не спасла бы от дубля "Vlad@x.ru" / "vlad@x.ru".
        """
        mutable = data.copy()  # QueryDict из multipart immutable, копируем
        email = mutable.get("email")
        if isinstance(email, str):
            mutable["email"] = email.strip().lower()
        return super().to_internal_value(mutable)

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        """Кросс-полевые проверки: совпадение паролей и его стойкость."""
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError({"password_confirm": ["Пароли не совпадают."]})
        candidate = User(username=attrs.get("username", ""), email=attrs.get("email", ""))
        try:
            validate_password(attrs["password"], user=candidate)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"password": list(exc.message)}) from exc
        return attrs

    def create(self, validated_data: dict[str, Any]) -> User:
        """Создаём пользователя через менеджер — он хеширует пароль."""
        validated_data.pop("password_confirm")
        password: str = validated_data.pop("password")
        return User.objects.create_user(password=password, **validated_data)


class LogoutSerializer(serializers.Serializer):
    """Приём refresh-токена для занесения в чёрный список."""
    refresh = serializers.CharField(write_only=True)

    def validate_refresh(self, value: str) -> str:
        try:
            token = RefreshToken(value)
        except TokenError as exc:
            raise serializers.ValidationError(["Некорректный или просроченный refresh-токен."]) from exc
        if str(token["user_id"]) != str(self.context["request"].user.pk):
            raise serializers.ValidationError(["Токен принадлежит другому пользователю."])
        return value
    