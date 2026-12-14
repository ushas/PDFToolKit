import shutil
from pathlib import Path
import pymupdf
from pypdf import PdfReader
from pypdf.errors import PdfReadError
from rapidocr_onnxruntime import RapidOCR

ocr_engine = RapidOCR()

def _get_unique_path(directory: Path, filename: str) -> Path:
    """Returns a unique file path by appending _1, _2, etc. if the file already exists."""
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

def store_pdf_in_content(source_pdf_path: str, folder_path: str = "content") -> tuple[bool, str, Path | None]:
    """Step 1: Immediately copies the uploaded PDF into 'content' without overwriting."""
    source_pdf = Path(source_pdf_path)
    content_dir = Path(folder_path)

    if not content_dir.exists() or not content_dir.is_dir():
        try:
            content_dir.mkdir(parents=True, exist_ok=True)
        except PermissionError:
            return False, f"Error: Folder '{content_dir}' is not available.", None

    if not source_pdf.exists() or not source_pdf.is_file():
        return False, f"Error: Source file '{source_pdf.name}' was not found.", None

    try:
        if source_pdf.parent.resolve() != content_dir.resolve():
            saved_pdf_path = _get_unique_path(content_dir, source_pdf.name)
            shutil.copy2(source_pdf, saved_pdf_path)
        else:
            saved_pdf_path = source_pdf

        return True, f"Uploaded '{saved_pdf_path.name}' to '{content_dir}/'.", saved_pdf_path
    except PermissionError:
        return False, f"Error: Permission denied storing PDF in '{content_dir}'.", None
    except Exception as e:
        return False, f"Error uploading file: {e}", None

def _extract_page_with_ocr(pdf_path: Path, page_index: int) -> str:
    """Renders an image-based PDF page and extracts text using RapidOCR."""
    with pymupdf.open(pdf_path) as doc:
        page = doc[page_index]
        pix = page.get_pixmap(matrix=pymupdf.Matrix(2, 2))
        img_bytes = pix.tobytes("png")

    result, _ = ocr_engine(img_bytes)
    if not result:
        return ""
    return "\n".join(line[1] for line in result)

def extract_pdf_to_output(pdf_filename: str, folder_path: str = "content") -> tuple[bool, str, Path | None]:
    """Step 2: Reads the PDF from 'content' and writes text to a new unique .txt file."""
    content_dir = Path(folder_path)
    pdf_path = content_dir / pdf_filename

    if not content_dir.exists() or not content_dir.is_dir():
        return False, f"Error: Folder '{content_dir}' is not available.", None

    if not pdf_path.exists() or not pdf_path.is_file():
        return False, f"Error: '{pdf_filename}' is not present in '{content_dir}'.", None

    # Create a unique .txt filename matching the uploaded PDF (never overwrites)
    output_path = _get_unique_path(content_dir, f"{pdf_path.stem}.txt")

    try:
        reader = PdfReader(pdf_path)
        extracted_text = []

        for page_index, page in enumerate(reader.pages):
            page_num = page_index + 1
            text = page.extract_text() or ""

            if not text.strip():
                text = _extract_page_with_ocr(pdf_path, page_index)

            if text.strip():
                extracted_text.append(f"--- Page {page_num} ---\n{text.strip()}")

        if not extracted_text:
            return False, "Warning: No text could be extracted from this PDF.", None

        full_text = "\n\n".join(extracted_text)

        with open(output_path, mode="w", encoding="utf-8") as txt_file:
            txt_file.write(full_text)

        # Consistent clean status message for both standard and image PDFs
        return True, f"Extracted {len(reader.pages)} page(s) to '{output_path.name}'.", output_path

    except PdfReadError:
        return False, f"Error: '{pdf_filename}' is corrupted or not a valid PDF.", None
    except PermissionError:
        return False, f"Error: Permission denied accessing '{output_path}'.", None
    except Exception as e:
        return False, f"Unexpected error: {e}", None
