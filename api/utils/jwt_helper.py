# api/utils/jwt_helper.py
import jwt
from datetime import datetime, timedelta
from django.conf import settings

# default expiry: 4 hours (configurable)
ACCESS_TOKEN_EXPIRE_HOURS = int(getattr(settings, "ACCESS_TOKEN_EXPIRE_HOURS", 4))


def create_access_token(user_id: str, role: str, expire_hours: int = None) -> str:
    """
    Tạo JWT access token với user_id và role.
    """
    if expire_hours is None:
        expire_hours = ACCESS_TOKEN_EXPIRE_HOURS

    payload = {
        "user_id": str(user_id),
        "role": role,
        "exp": datetime.utcnow() + timedelta(hours=expire_hours),
        "iat": datetime.utcnow(),
    }

    secret = getattr(settings, "JWT_SECRET", settings.SECRET_KEY)
    token = jwt.encode(payload, secret, algorithm="HS256")

    # PyJWT v2.x trả về str, v1.x trả về bytes
    if isinstance(token, bytes):
        token = token.decode("utf-8")
    return token


def decode_token(token: str) -> dict | None:
    """
    Giải mã JWT token. Trả về payload nếu hợp lệ,
    None nếu token hết hạn hoặc không hợp lệ.
    """
    secret = getattr(settings, "JWT_SECRET", settings.SECRET_KEY)
    try:
        payload = jwt.decode(token, secret, algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError:
        # Token hết hạn
        return None
    except jwt.InvalidTokenError:
        # Token không hợp lệ
        return None
