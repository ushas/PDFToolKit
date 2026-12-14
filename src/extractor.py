import shutil
from pathlib import Path
import pymupdf
from pypdf import PdfReader
from pypdf.errors import PdfReadError
from rapidocr_onnxruntime import RapidOCR

ocr_engine = RapidOCR()

def _get_unique_path(directory: Path, filename: str) -> Path:
    target = directory / filename
    if not target.exists():
        return target

    stem = target.stem
    suffix = target.suffix
    counter = 1
    while True:
        new_target = directory / f"{stem}_{counter}{suffix}"
        if not new_target.exists():
            return new_target
        counter += 1

def _extract_page_with_ocr(pdf_path: Path, page_index: int) -> str:
    with pymupdf.open(pdf_path) as doc:
        page = doc[page_index]
        pix = page.get_pixmap(matrix=pymupdf.Matrix(2, 2))
        img_bytes = pix.tobytes("png")

    result, _ = ocr_engine(img_bytes)
    if not result:
        return ""

    return "\n".join(line[1] for line in result)

def extract_pdf_to_text(pdf_file_path: str, output_folder: str = "content") -> tuple[bool, str, Path | None]:
    source_pdf = Path(pdf_file_path)
    content_dir = Path(output_folder)

    if not source_pdf.exists() or not source_pdf.is_file():
        return False, f"Error: '{source_pdf.name}' was not found.", None

    if not content_dir.exists():
        try:
            content_dir.mkdir(parents=True, exist_ok=True)
        except PermissionError:
            return False, f"Error: Permission denied creating '{content_dir}'.", None

    try:
        if source_pdf.parent.resolve() != content_dir.resolve():
            saved_pdf_path = _get_unique_path(content_dir, source_pdf.name)
            shutil.copy2(source_pdf, saved_pdf_path)
        else:
            saved_pdf_path = source_pdf

        output_txt_name = f"{saved_pdf_path.stem}.txt"
        output_path = _get_unique_path(content_dir, output_txt_name)

        reader = PdfReader(saved_pdf_path)
        extracted_text = []
        used_ocr = False

        for page_index, page in enumerate(reader.pages):
            page_num = page_index + 1
            text = page.extract_text() or ""

            if not text.strip():
                text = _extract_page_with_ocr(saved_pdf_path, page_index)
                if text.strip():
                    used_ocr = True

            if text.strip():
                extracted_text.append(f"--- Page {page_num} ---\n{text.strip()}")

        if not extracted_text:
            return False, "Warning: Could not detect any text even with OCR.", None

        full_text = "\n\n".join(extracted_text)

        with open(output_path, mode="w", encoding="utf-8") as txt_file:
            txt_file.write(full_text)

        method_note = " (via OCR)" if used_ocr else ""
        return True, f"Extracted {len(reader.pages)} page(s){method_note} to '{output_path.name}'!", output_path

    except PdfReadError:
        return False, "Error: The selected PDF is corrupted or invalid.", None
    except PermissionError:
        return False, "Error: Permission denied when saving files.", None
    except Exception as e:
        return False, f"Unexpected error: {e}", None
