import os
import cv2
import pytesseract
from PIL import Image
import numpy as np
import pdfplumber

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


class OCRService:
    @staticmethod
    def preprocess_image(image_path: str, scale: float = 1.5) -> str:
        """
        Tiền xử lý ảnh tối ưu cho OCR văn bản scan:
        - Grayscale
        - Làm nét nhẹ
        - Khử nhiễu bằng bilateral
        - Không threshold (giữ ảnh gốc)
        """
        img = cv2.imread(image_path)
        if img is None:
            return None

        # Grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # Phóng to ảnh nhẹ để Tesseract nhận dạng tốt hơn
        h, w = gray.shape[:2]
        new_w = int(w * scale)
        new_h = int(h * scale)
        up = cv2.resize(gray, (new_w, new_h), interpolation=cv2.INTER_CUBIC)

        # Unsharp mask nhẹ
        # Gaussian blur nhẹ để tạo nền, rồi trừ để tăng biên
        blur = cv2.GaussianBlur(up, (0, 0), sigmaX=0.8, sigmaY=0.8)
        # amount=0.6: mức tăng nét vừa phải, threshold=0 tránh vỡ chữ
        sharpen = cv2.addWeighted(up, 1.0 + 0.6, blur, -0.6, 0)

        # Khử nhiễu nhẹ: median blur kernel nhỏ (giữ nét biên tốt hơn bilateral khi chữ mảnh)
        denoised = cv2.medianBlur(sharpen, 3)

        # Lưu ảnh tạm
        root, ext = os.path.splitext(image_path)
        processed_path = f"{root}_processed{ext}"
        cv2.imwrite(processed_path, denoised)

        return processed_path



    @staticmethod
    def process_image(image_path: str, lang: str = "vie") -> dict:
        """
        OCR cho ảnh (jpg/png).
        """
        processed_path = OCRService.preprocess_image(image_path)
        if not processed_path:
            return {"error": f"Không thể đọc ảnh từ đường dẫn: {image_path}"}

        try:
            img = Image.open(processed_path)
        except Exception as e:
            return {"error": f"Không thể mở ảnh sau xử lý: {str(e)}"}

        text = pytesseract.image_to_string(img, lang=lang)
        data = pytesseract.image_to_data(
            img, lang=lang, output_type=pytesseract.Output.DICT
        )

        confidences = [int(conf) for conf in data["conf"] if conf != "-1"]
        accuracy = sum(confidences) / len(confidences) if confidences else 0

        positions = []
        for i in range(len(data["text"])):
            if data["text"][i].strip():
                positions.append(
                    {
                        "text": data["text"][i],
                        "left": data["left"][i],
                        "top": data["top"][i],
                        "width": data["width"][i],
                        "height": data["height"][i],
                        "conf": data["conf"][i],
                    }
                )

        return {"text": text.strip(), "accuracy": accuracy, "positions": positions}

    @staticmethod
    def process_pdf(pdf_path: str) -> dict:
        """
        Trích xuất text + vị trí từ PDF bằng pdfplumber.
        """
        try:
            all_text = []
            all_positions = []

            with pdfplumber.open(pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages, start=1):
                    # Lấy text toàn trang
                    text = page.extract_text() or ""
                    all_text.append(text)

                    # Lấy chi tiết từng từ với vị trí
                    words = page.extract_words()
                    for w in words:
                        all_positions.append(
                            {
                                "page": page_num,
                                "text": w["text"],
                                "x0": w["x0"],  # tọa độ trái
                                "top": w["top"],  # tọa độ trên
                                "x1": w["x1"],  # tọa độ phải
                                "bottom": w["bottom"],  # tọa độ dưới
                            }
                        )

            return {
                "text": "\n".join(all_text).strip(),
                "accuracy": 100,  # vì lấy text gốc, không OCR
                "positions": all_positions,
            }
        except Exception as e:
            return {"error": f"Không thể đọc PDF: {str(e)}"}
