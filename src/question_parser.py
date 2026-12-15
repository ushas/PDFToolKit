import json
import re
from pathlib import Path
from pypdf import PdfReader
from src.question_models import (
    BaseQuestion,
    SubjectiveQuestion,
    TrueFalseQuestion,
    MultipleChoiceQuestion
)

def build_question_object(
        subject_name: str,
        chapter_name: str,
        question_text: str,
        options: list[str],
        correct_answer: str,
        source_pdf: str
) -> BaseQuestion:
    """Instantiates SubjectiveQuestion, TrueFalseQuestion, or MultipleChoiceQuestion."""
    if not options:
        return SubjectiveQuestion(
            subject_name=subject_name,
            chapter_name=chapter_name,
            question_text=question_text,
            model_answer=correct_answer,
            source_pdf=source_pdf
        )

    normalized = [opt.lower() for opt in options]
    if len(options) == 2 and set(normalized) == {"true", "false"}:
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
    """Parses Subjective, True/False, and Multiple-Choice questions from a PDF."""
    from src.extractor import _extract_page_with_ocr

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

    q_pattern_str = str(raw_cfg.get("db_regex", r"^(?:Q\.?\s*\d+\s*[-\.:\)]\s*|\d+[\.\)]\s*).*")).strip()
    if not q_pattern_str:
        return False, f"Error: Key 'db_regex' was not found or is empty in '{config_path}'.", []

    opt_pattern_str = str(raw_cfg.get("options_regex", r"^(?:[A-Da-d][\)\.]\s*.*|True|False)$")).strip()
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

        # Track active chapter dynamically if user selects "All chapters"
        use_auto_chapter = chapter_name.strip().lower() == "all chapters"
        active_chapter = "All chapters" if use_auto_chapter else chapter_name.strip()

        for page_index in target_indices:
            text = reader.pages[page_index].extract_text() or ""
            if not text.strip():
                text = _extract_page_with_ocr(pdf_path, page_index)

            for line in text.splitlines():
                clean_line = line.strip()
                if not clean_line:
                    continue

                # Detect chapter/section headings (e.g., "Chapter 1: Matter", "Chapter 2: Structure of Atom")
                chap_match = re.match(r"^(?:Chapter|Section|Unit|Part)\s+\d+(?:\s*[:\-]\s*.*)?$", clean_line, re.IGNORECASE)
                if chap_match:
                    # Flush any question completed right before the new chapter heading
                    if current_q_text is not None:
                        questions.append(build_question_object(
                            subject_name, active_chapter, current_q_text,
                            current_options, current_answer, pdf_path.name
                        ))
                        current_q_text = None
                        current_options = []
                        current_answer = ""

                    if use_auto_chapter:
                        active_chapter = clean_line
                    continue

                if q_regex.match(clean_line):
                    if current_q_text is not None:
                        questions.append(build_question_object(
                            subject_name, active_chapter, current_q_text,
                            current_options, current_answer, pdf_path.name
                        ))
                    current_q_text = re.sub(r"^(?:Q\.?\s*\d+\s*[-\.:\)]\s*|\d+[\.\)]\s*)", "", clean_line).strip()
                    current_options = []
                    current_answer = ""

                elif current_q_text is not None and ans_regex and ans_regex.match(clean_line):
                    match = ans_regex.match(clean_line)
                    current_answer = match.group(1).strip() if (match and match.lastindex) else clean_line

                elif current_q_text is not None:
                    if opt_regex and opt_regex.match(clean_line):
                        current_options.append(clean_line)
                    elif (
                            current_q_text.endswith(("?", ":"))
                            and len(clean_line) <= 35
                            and not clean_line.endswith(("?", ".", ":"))
                    ):
                        current_options.append(clean_line)
                    elif not current_options:
                        current_q_text = f"{current_q_text} {clean_line}".strip()

        if current_q_text is not None:
            questions.append(build_question_object(
                subject_name, active_chapter, current_q_text,
                current_options, current_answer, pdf_path.name
            ))

        if not questions:
            return False, "Warning: No questions matched 'db_regex' in config.json.", []

        return True, f"Parsed {len(questions)} question(s).", questions

    except Exception as e:
        return False, f"Error parsing questions: {e}", []
