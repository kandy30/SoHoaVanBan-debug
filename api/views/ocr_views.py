import os
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from api.auth import JWTAuthentication
from api.permissions import IsEmployee
from rest_framework import status
from api.storage.ocr_service import OCRService

class OCRProcessView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated, IsEmployee]

    def post(self, request):
        file = request.FILES.get("file")
        if not file:
            return Response({"detail": "Chưa có file upload"}, status=status.HTTP_400_BAD_REQUEST)

        # Lưu file vào media/ocr_uploads
        upload_dir = os.path.join("media", "ocr_uploads")
        os.makedirs(upload_dir, exist_ok=True)
        file_path = os.path.join(upload_dir, file.name)

        with open(file_path, "wb+") as destination:
            for chunk in file.chunks():
                destination.write(chunk)

        # Phân biệt ảnh và PDF
        ext = os.path.splitext(file.name)[1].lower()
        if ext in [".jpg", ".jpeg", ".png"]:
            result = OCRService.process_image(file_path)
        elif ext == ".pdf":
            result = OCRService.process_pdf(file_path)
        else:
            return Response({"detail": "Định dạng không hỗ trợ"}, status=status.HTTP_400_BAD_REQUEST)

        return Response(result, status=status.HTTP_200_OK)
