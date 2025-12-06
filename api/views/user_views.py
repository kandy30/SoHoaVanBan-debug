# api/views/user_views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.db import IntegrityError

from api.auth import JWTAuthentication
from api.permissions import IsAdmin
from api.serializers.user_serializer import UserSerializer
from api.models.user import User


class CreateUserView(APIView):
    """
    Chỉ admin mới được tạo user.
    """

    authentication_classes = [JWTAuthentication]
    # permission_classes = [IsAuthenticated, IsAdmin]

    def post(self, request):
        serializer = UserSerializer(data=request.data)
        if serializer.is_valid():
            try:
                user = serializer.save()
            except IntegrityError:
                return Response(
                    {"username": ["Tên đăng nhập đã tồn tại."]},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            return Response(
                {
                    "message": "Tạo tài khoản thành công",
                    "id": str(user.id),
                    "username": user.username,
                    "role": user.role,
                },
                status=status.HTTP_201_CREATED,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ListUsersView(APIView):
    """
    Admin có thể xem danh sách user.
    """

    authentication_classes = [JWTAuthentication]
    # permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request):
        users = User.objects.all()
        serializer = UserSerializer(users, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class RetrieveUserView(APIView):
    """
    Admin có thể xem chi tiết 1 user.
    """

    authentication_classes = [JWTAuthentication]
    # permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request, pk):
        try:
            user = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return Response(
                {"detail": "Không tìm thấy user."}, status=status.HTTP_404_NOT_FOUND
            )

        serializer = UserSerializer(user)
        return Response(serializer.data, status=status.HTTP_200_OK)


class UpdateUserView(APIView):
    """
    Admin có thể cập nhật thông tin user.
    """

    authentication_classes = [JWTAuthentication]
    # permission_classes = [IsAuthenticated, IsAdmin]

    def put(self, request, pk):
        try:
            user = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return Response(
                {"detail": "Không tìm thấy user."}, status=status.HTTP_404_NOT_FOUND
            )

        serializer = UserSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {"message": "Cập nhật thành công", "user": serializer.data},
                status=status.HTTP_200_OK,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteUserView(APIView):
    """
    Admin có thể xóa user.
    """

    authentication_classes = [JWTAuthentication]
    # permission_classes = [IsAuthenticated, IsAdmin]

    def delete(self, request, pk):
        try:
            user = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return Response(
                {"detail": "Không tìm thấy user."}, status=status.HTTP_404_NOT_FOUND
            )

        user.delete()
        return Response(
            {"message": "Xóa user thành công."}, status=status.HTTP_204_NO_CONTENT
        )
