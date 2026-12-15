import os
from pathlib import Path
import pymupdf
from pypdf import PdfReader
from pypdf.errors import PdfReadError
from rapidocr_onnxruntime import RapidOCR

ocr_engine = RapidOCR()

def scan_folder_tree_pdfs(target_folder: Path | None) -> tuple[bool, list[str], list[Path]]:
    """Traverses starting from 'target_folder', including root files and all sub-folders."""
    if target_folder is None or not target_folder.exists() or not target_folder.is_dir():
        return False, ["Please select a folder from the browser before traversing or extracting."], []

    base_dir = target_folder.resolve()
    messages: list[str] = []
    discovered_pdfs: list[Path] = []

    for root_str, dirs, files in os.walk(base_dir):
        current_dir = Path(root_str)
        dirs.sort()

        display_folder = f"{base_dir.name}/" if current_dir == base_dir else f"{base_dir.name}/{current_dir.relative_to(base_dir).as_posix()}/"
        pdf_files = sorted([current_dir / f for f in files if f.lower().endswith(".pdf")])

        if not pdf_files:
            messages.append(f"'{display_folder}': No PDF files present.")
        else:
            discovered_pdfs.extend([p.resolve() for p in pdf_files])

    return True, messages, discovered_pdfs

def _extract_single_pdf(pdf_path: Path) -> str:
    """Extracts text from a PDF using pypdf, with RapidOCR fallback for image-based pages."""
    reader = PdfReader(pdf_path)
    extracted_pages = []

    with pymupdf.open(pdf_path) as fitz_doc:
        for page_index, page in enumerate(reader.pages):
            text = page.extract_text() or ""
            if not text.strip():
                pix = fitz_doc[page_index].get_pixmap(matrix=pymupdf.Matrix(2, 2))
                result, _ = ocr_engine(pix.tobytes("png"))
                if result:
                    text = "\n".join(line[1] for line in result)
            if text.strip():
                extracted_pages.append(f"--- Page {page_index + 1} ---\n{text.strip()}")

    return "\n\n".join(extracted_pages)

def extract_selected_pdfs(pdf_paths: list[Path]) -> tuple[bool, dict[Path, Path], dict[Path, str]]:
    """Extracts ONLY checked PDFs into '<pdf_name>.txt' inside their respective folders."""
    generated_map: dict[Path, Path] = {}
    errors_map: dict[Path, str] = {}

    if not pdf_paths:
        return False, generated_map, errors_map

    for pdf_file in pdf_paths:
        if not pdf_file.exists() or not pdf_file.is_file():
            errors_map[pdf_file] = "PDF file not found"
            continue

        output_txt_path = pdf_file.parent / f"{pdf_file.stem}.txt"
        try:
            content = _extract_single_pdf(pdf_file)
            if not content.strip():
                errors_map[pdf_file] = "No extractable text"
                continue

            if not output_txt_path.exists():
                output_txt_path.touch()

            with open(output_txt_path, mode="w", encoding="utf-8") as txt_file:
                txt_file.write(content)

            generated_map[pdf_file] = output_txt_path

        except PdfReadError:
            errors_map[pdf_file] = "Corrupted PDF"
        except PermissionError:
            errors_map[pdf_file] = "Permission denied"
        except Exception as e:
            errors_map[pdf_file] = f"Error: {e}"

    return len(generated_map) > 0, generated_map, errors_map
