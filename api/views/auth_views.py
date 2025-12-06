# api/views/auth_views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from api.models.user import User
from api.utils.password_helper import verify_password
from api.utils.jwt_helper import create_access_token
from rest_framework.permissions import IsAuthenticated
from api.auth import JWTAuthentication
from api.utils.validator import validate_username, validate_password


class LoginView(APIView):
    authentication_classes = []  # không cần auth để login

    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")

        # kiểm tra đầu vào
        if not username or not password:
            return Response(
                {"detail": "Tên đăng nhập và mật khẩu là bắt buộc."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            validate_username(username)
            validate_password(password)
        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            return Response(
                {"detail": "Sai tên đăng nhập hoặc mật khẩu."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not verify_password(password, user.password):
            return Response(
                {"detail": "Sai tên đăng nhập hoặc mật khẩu."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        token = create_access_token(user_id=user.id, role=user.role)
        request.session["access_token"] = token

        return Response(
            {
                "message": "Đăng nhập thành công",
                "access_token": token,
                "user_id": user.id,
                "username": user.username,
                "role": user.role,
                "full_name": user.full_name,
            },
            status=status.HTTP_200_OK,
        )

class LogoutView(APIView):
    """
    Logout: với JWT thì chỉ cần client xoá token.
    Nếu bạn có cơ chế blacklist thì thêm vào DB/cache ở đây.
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        # Nếu bạn dùng session để lưu token thì xoá session
        request.session.pop("access_token", None)

        return Response(
            {"message": "Đăng xuất thành công"},
            status=status.HTTP_200_OK
        )