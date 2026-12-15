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

    stem, suffix = target.stem, target.suffix
    counter = 1
    while True:
        new_target = directory / f"{stem}_{counter}{suffix}"
        if not new_target.exists():
            return new_target
        counter += 1

def store_pdf_in_content(source_pdf_path: str, folder_path: str = "content") -> tuple[bool, str, Path | None]:
    """Copies the chosen PDF into '/content' if it isn't already stored there. Overwrites if exists"""
    source_pdf = Path(source_pdf_path)
    content_dir = Path(folder_path)

    # Error Handling 1: Folder is not available
    if not content_dir.exists() or not content_dir.is_dir():
        try:
            content_dir.mkdir(parents=True, exist_ok=True)
        except PermissionError:
            return False, f"Folder '{content_dir}' is not available.", None

    if not source_pdf.exists() or not source_pdf.is_file():
        return False, f"Source file '{source_pdf.name}' was not found.", None

    try:
        if source_pdf.parent.resolve() != content_dir.resolve():
            saved_pdf_path = _get_unique_path(content_dir, source_pdf.name)
            shutil.copy2(source_pdf, saved_pdf_path)
        else:
            saved_pdf_path = source_pdf

        return True, f"Ready ('{saved_pdf_path.name}' in /content).", saved_pdf_path
    except PermissionError:
        return False, f"Permission denied storing PDF in '{content_dir}'.", None
    except Exception as e:
        return False, f"Error uploading file: {e}", None

def _extract_page_with_ocr(pdf_path: Path, page_index: int) -> str:
    """Renders a single PDF page at 2x resolution and extracts text using OCR."""
    with pymupdf.open(pdf_path) as doc:
        page = doc[page_index]
        pix = page.get_pixmap(matrix=pymupdf.Matrix(2, 2))
        img_bytes = pix.tobytes("png")

    result, _ = ocr_engine(img_bytes)
    return "\n".join(line[1] for line in result) if result else ""

def extract_pdf_to_output(
        pdf_filename: str,
        folder_path: str = "content",
        page_number: int | None = None
) -> tuple[bool, str, Path | None]:
    """
    Project 1 + Project 3:
    Reads the PDF from '/content' (or a sub-folder) and extracts either:
      - A specific 1-based 'page_number' if provided, OR
      - All pages if 'page_number' is None.
    Writes the extracted content to '<pdf_name>.txt' inside the same folder.
    """
    content_dir = Path(folder_path)
    pdf_path = content_dir / pdf_filename

    # Error Handling 1: Folder is not available
    if not content_dir.exists() or not content_dir.is_dir():
        return False, f"Folder '{content_dir}' is not available.", None

    # Error Handling 2: PDF file is not present in the folder / sub-folder
    if not pdf_path.exists() or not pdf_path.is_file():
        return False, f"'{pdf_filename}' is not present in '{content_dir}'.", None

    output_path = content_dir / f"{pdf_path.stem}.txt"

    try:
        reader = PdfReader(pdf_path)
        total_pages = len(reader.pages)

        if total_pages == 0:
            return False, "The selected PDF has 0 pages.", None

        # Validate specific page number if requested (Project 3)
        if page_number is not None:
            if page_number < 1 or page_number > total_pages:
                return False, f"Invalid page {page_number}. This PDF has {total_pages} page(s).", None
            target_indices = [page_number - 1]
        else:
            target_indices = list(range(total_pages))

        extracted_text = []
        for page_index in target_indices:
            page = reader.pages[page_index]
            text = page.extract_text() or ""
            if not text.strip():
                text = _extract_page_with_ocr(pdf_path, page_index)
            if text.strip():
                extracted_text.append(f"--- Page {page_index + 1} ---\n{text.strip()}")

        if not extracted_text:
            target_desc = f"page {page_number}" if page_number else "this PDF"
            return False, f"Warning: No text could be extracted from {target_desc}.", None

        # Error Handling 3: Output text file is not available (create automatically if missing)
        if not output_path.exists():
            output_path.touch()

        with open(output_path, mode="w", encoding="utf-8") as txt_file:
            txt_file.write("\n\n".join(extracted_text))

        if page_number is not None:
            return True, f"Extracted Page {page_number} (of {total_pages}) to '{output_path.name}'.", output_path
        return True, f"Extracted all {total_pages} page(s) to '{output_path.name}'.", output_path

    except PdfReadError:
        return False, f"'{pdf_filename}' is corrupted or not a valid PDF.", None
    except PermissionError:
        return False, f"Permission denied accessing '{output_path}'.", None
    except Exception as e:
        return False, f"Unexpected error: {e}", None
