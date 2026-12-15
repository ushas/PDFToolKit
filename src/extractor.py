import json
import re
import shutil
from pathlib import Path
import pymupdf
from pypdf import PdfReader
from pypdf.errors import PdfReadError
from rapidocr_onnxruntime import RapidOCR
from src.question_models import (
    BaseQuestion,
    SubjectiveQuestion,
    TrueFalseQuestion,
    MultipleChoiceQuestion
)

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

def load_regex_from_config(config_path: str = "config.json") -> tuple[bool, str, re.Pattern | None]:
    """
    Loads and compiles the 'regex' value from config.json.
    Handles missing config file, invalid JSON, missing 'regex' key, empty regex, and invalid syntax.
    """
    cfg_file = Path(config_path)

    # Error Handling 4: Configuration file is not available
    if not cfg_file.exists() or not cfg_file.is_file():
        return False, f"Error: Configuration file '{config_path}' is not available.", None

    try:
        raw_data = json.loads(cfg_file.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        return False, f"Error: '{config_path}' contains invalid JSON ({e.msg}).", None
    except PermissionError:
        return False, f"Error: Permission denied reading '{config_path}'.", None

    # Error Handling 5: Configuration file does not have the regular expression
    if not isinstance(raw_data, dict) or "regex" not in raw_data:
        return False, f"Error: Key 'regex' was not found in '{config_path}'.", None

    pattern_str = str(raw_data["regex"]).strip()
    if not pattern_str:
        return False, f"Error: Regular expression for 'regex' in '{config_path}' is empty.", None

    try:
        compiled = re.compile(pattern_str, re.MULTILINE)
        return True, pattern_str, compiled
    except re.error as e:
        return False, f"Error: Invalid regular expression in '{config_path}' ({e}).", None

def store_pdf_in_content(source_pdf_path: str, folder_path: str = "content") -> tuple[bool, str, Path | None]:
    """Copies the chosen PDF into '/content' if it isn't already stored there."""
    source_pdf = Path(source_pdf_path)
    content_dir = Path(folder_path)

    # Error Handling 1: Folder is not available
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

        return True, f"Ready ('{saved_pdf_path.name}' in /content).", saved_pdf_path
    except PermissionError:
        return False, f"Error: Permission denied storing PDF in '{content_dir}'.", None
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
        page_number: int | None = None,
        use_regex: bool = True,
        config_path: str = "config.json"
) -> tuple[bool, str, Path | None]:
    """
    Project 1 + Project 3 + Project 4:
    Reads the PDF from '/content' (or sub-folder), optionally restricts to 'page_number',
    and if 'use_regex' is True, reads 'regex' from 'config.json' and writes ONLY matching content.
    """
    content_dir = Path(folder_path)
    pdf_path = content_dir / pdf_filename

    # Error Handling 1: Folder is not available
    if not content_dir.exists() or not content_dir.is_dir():
        return False, f"Error: Folder '{content_dir}' is not available.", None

    # Error Handling 2: PDF file is not present in the folder / sub-folder
    if not pdf_path.exists() or not pdf_path.is_file():
        return False, f"Error: '{pdf_filename}' is not present in '{content_dir}'.", None

    # Error Handling 4 & 5: Validate config.json & regex pattern when regex mode is enabled
    compiled_regex: re.Pattern | None = None
    if use_regex:
        cfg_ok, cfg_msg_or_pattern, compiled_regex = load_regex_from_config(config_path)
        if not cfg_ok or compiled_regex is None:
            return False, cfg_msg_or_pattern, None

    output_path = content_dir / f"{pdf_path.stem}.txt"

    try:
        reader = PdfReader(pdf_path)
        total_pages = len(reader.pages)

        if total_pages == 0:
            return False, "Error: The selected PDF has 0 pages.", None

        if page_number is not None:
            if page_number < 1 or page_number > total_pages:
                return False, f"Error: Invalid page {page_number}. This PDF has {total_pages} page(s).", None
            target_indices = [page_number - 1]
        else:
            target_indices = list(range(total_pages))

        extracted_blocks = []
        total_matches = 0

        for page_index in target_indices:
            page = reader.pages[page_index]
            text = page.extract_text() or ""
            if not text.strip():
                text = _extract_page_with_ocr(pdf_path, page_index)
            if not text.strip():
                continue

            if use_regex and compiled_regex is not None:
                # Find all matches on this page; if regex uses capture groups, join non-empty groups
                raw_matches = compiled_regex.findall(text)
                cleaned_matches = []
                for m in raw_matches:
                    if isinstance(m, tuple):
                        joined = " ".join(part for part in m if part).strip()
                        if joined:
                            cleaned_matches.append(joined)
                    elif str(m).strip():
                        cleaned_matches.append(str(m).strip())

                if cleaned_matches:
                    total_matches += len(cleaned_matches)
                    extracted_blocks.append(f"--- Page {page_index + 1} Matches ---\n" + "\n".join(cleaned_matches))
            else:
                extracted_blocks.append(f"--- Page {page_index + 1} ---\n{text.strip()}")

        if not extracted_blocks:
            if use_regex:
                return False, "Warning: No content in the PDF matched the regular expression in config.json.", None
            target_desc = f"page {page_number}" if page_number else "this PDF"
            return False, f"Warning: No text could be extracted from {target_desc}.", None

        # Error Handling 3: Output text file is not available (create automatically if missing)
        if not output_path.exists():
            output_path.touch()

        with open(output_path, mode="w", encoding="utf-8") as txt_file:
            txt_file.write("\n\n".join(extracted_blocks))

        if use_regex:
            page_note = f" on Page {page_number}" if page_number else ""
            return True, f"Matched {total_matches} item(s){page_note} -> '{output_path.name}'.", output_path

        if page_number is not None:
            return True, f"Extracted Page {page_number} (of {total_pages}) to '{output_path.name}'.", output_path
        return True, f"Extracted all {total_pages} page(s) to '{output_path.name}'.", output_path

    except PdfReadError:
        return False, f"Error: '{pdf_filename}' is corrupted or not a valid PDF.", None
    except PermissionError:
        return False, f"Error: Permission denied accessing '{output_path}'.", None
    except Exception as e:
        return False, f"Unexpected error: {e}", None

def _build_question_object(
        subject_name: str,
        chapter_name: str,
        question_text: str,
        options: list[str],
        correct_answer: str,
        source_pdf: str
) -> BaseQuestion:
    """Factory helper instantiating the appropriate Question subclass based on parsed options."""
    if not options:
        return SubjectiveQuestion(
            subject_name=subject_name,
            chapter_name=chapter_name,
            question_text=question_text,
            model_answer=correct_answer,
            source_pdf=source_pdf
        )

    normalized_opts = [opt.lower() for opt in options]
    if len(options) == 2 and set(normalized_opts) == {"true", "false"}:
        return TrueFalseQuestion(
            subject_name=subject_name,
            chapter_name=chapter_name,
            question_text=question_text,
            options=options,
            correct_answer=correct_answer,
            source_pdf=source_pdf
        )

    return MultipleChoiceQuestion(
        subject_name=subject_name,
        chapter_name=chapter_name,
        question_text=question_text,
        options=options,
        correct_answer=correct_answer,
        source_pdf=source_pdf
    )

def parse_questions_from_pdf(
        pdf_filename: str,
        subject_name: str,
        chapter_name: str,
        folder_path: str = "content",
        page_number: int | None = None,
        config_path: str = "config.json"
) -> tuple[bool, str, list[BaseQuestion]]:
    """
    Parses Subjective, True/False, and Multiple-Choice questions from a PDF
    and returns polymorphic BaseQuestion subclass instances.
    """
    content_dir = Path(folder_path)
    pdf_path = content_dir / pdf_filename

    if not content_dir.exists() or not content_dir.is_dir():
        return False, f"Error: Folder '{content_dir}' is not available.", []
    if not pdf_path.exists() or not pdf_path.is_file():
        return False, f"Error: '{pdf_filename}' is not present in '{content_dir}'.", []

    cfg_file = Path(config_path)
    if not cfg_file.exists():
        return False, f"Error: Configuration file '{config_path}' is not available.", []

    try:
        raw_cfg = json.loads(cfg_file.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        return False, f"Error: Invalid JSON in '{config_path}' ({e.msg}).", []

    # Supports both '1. Question' and 'Q1 - Question' formats via db_regex
    q_pattern_str = str(raw_cfg.get("db_regex", r"^(?:Q\d+\s*-\s*|\d+[\.\)]\s+).*")).strip()
    if not q_pattern_str:
        return False, f"Error: Key 'db_regex' was not found or is empty in '{config_path}'.", []

    opt_pattern_str = str(raw_cfg.get("options_regex", r"^[A-Da-d][\)\.]\s+.*")).strip()
    ans_pattern_str = str(raw_cfg.get("answer_regex", r"^Answer:\s*(.+)")).strip()

    try:
        q_regex = re.compile(q_pattern_str)
        opt_regex = re.compile(opt_pattern_str) if opt_pattern_str else None
        ans_regex = re.compile(ans_pattern_str) if ans_pattern_str else None
    except re.error as e:
        return False, f"Error: Invalid regular expression in '{config_path}' ({e}).", []

    try:
        reader = PdfReader(pdf_path)
        total_pages = len(reader.pages)
        if page_number is not None:
            if page_number < 1 or page_number > total_pages:
                return False, f"Error: Invalid page {page_number}. PDF has {total_pages} page(s).", []
            target_indices = [page_number - 1]
        else:
            target_indices = list(range(total_pages))

        questions: list[BaseQuestion] = []
        current_q_text: str | None = None
        current_options: list[str] = []
        current_answer: str = ""

        for page_index in target_indices:
            text = reader.pages[page_index].extract_text() or ""
            if not text.strip():
                text = _extract_page_with_ocr(pdf_path, page_index)

            for line in text.splitlines():
                clean_line = line.strip()
                if not clean_line:
                    continue

                if q_regex.match(clean_line):
                    if current_q_text is not None:
                        questions.append(_build_question_object(
                            subject_name, chapter_name, current_q_text,
                            current_options, current_answer, pdf_path.name
                        ))
                    # Strip leading '1. ', '1) ', or 'Q1 - ' prefix
                    current_q_text = re.sub(r"^(?:Q\d+\s*-\s*|\d+[\.\)]\s*)", "", clean_line).strip()
                    current_options = []
                    current_answer = ""

                elif current_q_text is not None and ans_regex and ans_regex.match(clean_line):
                    match = ans_regex.match(clean_line)
                    current_answer = match.group(1).strip() if (match and match.lastindex) else clean_line

                elif current_q_text is not None:
                    # Match either labeled options (A) ...) OR plain lines like True / False / Red / Blue
                    if (opt_regex and opt_regex.match(clean_line)) or not clean_line.lower().startswith("answer:"):
                        current_options.append(clean_line)

        if current_q_text is not None:
            questions.append(_build_question_object(
                subject_name, chapter_name, current_q_text,
                current_options, current_answer, pdf_path.name
            ))

        if not questions:
            return False, "Warning: No questions matched 'db_regex' in config.json.", []

        return True, f"Parsed {len(questions)} question(s).", questions

    except Exception as e:
        return False, f"Error parsing questions: {e}", []