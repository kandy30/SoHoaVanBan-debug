import datetime
import jwt
from django.conf import settings
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from api.models.user import User


class JWTAuthentication(BaseAuthentication):
    """
    Custom JWT Authentication cho toàn hệ thống.
    """

    def authenticate(self, request):
        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return None  # để DRF xử lý tiếp authentication khác nếu có

        try:
            prefix, token = auth_header.split(" ", 1)
        except ValueError:
            raise AuthenticationFailed("Định dạng header Authorization không hợp lệ")

        if prefix.lower() != "bearer":
            raise AuthenticationFailed("Header Authorization phải bắt đầu bằng Bearer")

        return self.authenticate_credentials(token)

    def authenticate_credentials(self, token):
        secret = getattr(settings, "JWT_SECRET", settings.SECRET_KEY)
        try:
            payload = jwt.decode(token, secret, algorithms=["HS256"])
        except jwt.ExpiredSignatureError:
            raise AuthenticationFailed("Token đã hết hạn")
        except jwt.InvalidTokenError:
            raise AuthenticationFailed("Token không hợp lệ")

        try:
            user = User.objects.get(id=payload["user_id"])
        except User.DoesNotExist:
            raise AuthenticationFailed("Không tìm thấy người dùng")

        return (user, token)


def generate_jwt(user, expire_hours: int = 12) -> str:
    """
    Tạo JWT token cho user
    """
    payload = {
        "user_id": user.id,
        "email": user.email,
        "role": getattr(user, "role", None),
        "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=expire_hours),
        "iat": datetime.datetime.utcnow(),
    }

    secret = getattr(settings, "JWT_SECRET", settings.SECRET_KEY)
    token = jwt.encode(payload, secret, algorithm="HS256")

    if isinstance(token, bytes):  # PyJWT v1.x trả về bytes
        token = token.decode("utf-8")
    return token
