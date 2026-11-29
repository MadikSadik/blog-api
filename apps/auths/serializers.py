from typing import Any

from rest_framework.serializers import (
    CharField,
    EmailField,
    ModelSerializer,
    Serializer,
    ValidationError,
)

from django.contrib.auth import password_validation

from apps.auths.constants import EMAIL_EXISTS_MESSAGE, INVALID_LOGIN_MESSAGE
from apps.auths.models import User


class UserSerializer(ModelSerializer):
    """Shows a user. Only first_name and last_name can be changed"""

    class Meta:
        model = User
        fields = ('id', 'email', 'first_name', 'last_name')
        read_only_fields = ('id', 'email')


class RegisterSerializer(ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'email', 'first_name', 'last_name', 'password')
        extra_kwargs = {'password': {'write_only': True}}

    def validate_email(self, value: str) -> str:
        email = value.lower()
        if User.objects.filter(email=email).exists():
            raise ValidationError(EMAIL_EXISTS_MESSAGE)
        return email

    def validate_password(self, value: str) -> str:
        password_validation.validate_password(value)
        return value

    def create(self, validated_data: dict[str, Any]) -> User:
        return User.objects.create_user(**validated_data)


class LoginSerializer(Serializer):
    email = EmailField()
    password = CharField()

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        user = User.objects.filter(email=attrs['email'].lower()).first()
        if user is None or not user.is_active or not user.check_password(attrs['password']):
            raise ValidationError(INVALID_LOGIN_MESSAGE)
        attrs['user'] = user
        return attrs


class UserShortSerializer(ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'first_name', 'last_name')
