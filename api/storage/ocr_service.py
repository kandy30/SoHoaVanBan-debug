import os, io
import cv2
import fitz
import pytesseract
from PIL import Image
import google.generativeai as genai
from django.conf import settings
import json

tesseract_path = os.path.join(
    os.path.dirname(__file__), "..", "..", "Tesseract-OCR", "tesseract.exe"
)
pytesseract.pytesseract.tesseract_cmd = os.path.abspath(tesseract_path)

genai.configure(api_key=settings.GENAI_KEY)


class OCRService:
    @staticmethod
    def extract_fields_with_gemini(text, page_count=None):
        prompt = f"""
        Bạn là hệ thống trích xuất dữ liệu văn bản OCR.
        Hãy phân tích nội dung và trả về JSON hợp lệ theo schema:

        {{
        "soVanBan": "",
        "ngayBanHanh": "",
        "trichYeu": "",
        "coQuanBanHanh": "",
        "loaiVanBan": "",
        "linhVuc": "",
        "nguoiKy": "",
        "chucVuNguoiKy": "",
        "pageCount": "{page_count}"
        }}

        YÊU CẦU:
        - Chỉ trả về JSON
        - Không thêm giải thích
        - Nếu không tìm thấy thì để ""
        Nội dung OCR:
        {text}
        """

        model = genai.GenerativeModel("models/gemini-2.5-flash")
        try:
            response = model.generate_content(prompt)
            raw_json = response.text.strip()

            try:
                return json.loads(raw_json)
            except json.JSONDecodeError:
                fixed = raw_json.replace("```json", "").replace("```", "")
                return json.loads(fixed)

        except Exception as e:
            # Nếu lỗi do quota hoặc API → fallback
            return {"error": str(e), "raw_text": prompt}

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

        return {
            "text": text.strip(),
            # "data": OCRService.extract_fields_with_gemini(text.strip(), image_path, 1),
            "accuracy": accuracy,
            "positions": positions,
        }

    @staticmethod
    def pdf_to_images(pdf_path):
        doc = fitz.open(pdf_path)
        images = []
        for page in doc:
            pix = page.get_pixmap(dpi=300)
            img = Image.open(io.BytesIO(pix.tobytes("png")))
            images.append(img)
        return images

    @staticmethod
    def process_pdf(pdf_path: str, lang: str = "vie") -> dict:
        """
        Xử lý PDF: nếu có text layer thì dùng pdfplumber,
        nếu là scan ảnh thì convert sang ảnh rồi OCR bằng pytesseract.
        """
        try:
            pages = OCRService.pdf_to_images(pdf_path)
        except Exception as e:
            return {"error": f"Không thể convert PDF sang ảnh: {str(e)}"}

        all_text = []
        all_positions = []
        page_count = len(pages)

        for idx, page in enumerate(pages, start=1):
            base, _ = os.path.splitext(pdf_path)
            safe_base = base.encode("ascii", "ignore").decode()  # bỏ ký tự Unicode
            tmp_img_path = f"{safe_base}_page{idx}.png"
            page.save(tmp_img_path, "PNG")
            result = OCRService.process_image(tmp_img_path, lang=lang)
            all_text.append(result.get("text", ""))
            for pos in result.get("positions", []):
                pos["page"] = idx
                all_positions.append(pos)

        return {
            "text": "\n".join(all_text).strip(),
            "data": OCRService.extract_fields_with_gemini(
                "\n".join(all_text), page_count
            ),
            "accuracy": 100,  # hoặc tính trung bình từ các trang OCR
            "positions": all_positions,
        }
