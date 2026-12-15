import json
import tkinter as tk
from tkinter import filedialog, simpledialog
from pathlib import Path
from src.extractor import (
    store_pdf_in_content,
    extract_pdf_to_output,
    load_regex_from_config,
    parse_questions_from_pdf
)
from src.db_handler import MySQLQuestionStore
from src.question_models import QuestionStoreInterface
from src.ui_project1_cont import Project1Card

class Project1Frame(tk.Frame):
    """Controller for Project 1, 3, 4, 5 & 8: PDF + Page + Config Regex + OOP MySQL Storage."""

    def __init__(self, parent, open_viewer_callback, default_pdf: str = "", default_page: str = ""):
        super().__init__(parent, bg="#F8FAFC")
        self.open_viewer = open_viewer_callback
        self.stored_pdf_name: str | None = None
        self.stored_folder: str = "content"
        self.output_file_path: Path | None = None

        self.page_var = tk.StringVar(value=default_page)
        self.subject_var = tk.StringVar(value="All Subjects")
        self.chapter_var = tk.StringVar(value="All Chapters")

        self._build_ui()
        if default_pdf:
            self._load_pdf_from_path(default_pdf, auto_extract=True)

    def _build_ui(self):
        for w in self.winfo_children():
            w.destroy()
        self.card = Project1Card(self, self)
        self._refresh_config_label()

    def _refresh_config_label(self):
        ok, msg_or_pattern, _ = load_regex_from_config("config.json")
        if ok:
            self.card.regex_label.config(text=f"Active Regex (config.json):  {msg_or_pattern}", fg="#0F172A")
        else:
            self.card.regex_label.config(text=msg_or_pattern, fg="#DC2626")

    def edit_config_regex(self):
        ok, current_val, _ = load_regex_from_config("config.json")
        new_pattern = simpledialog.askstring(
            "Edit config.json Regex",
            "Enter regular expression for key 'regex' in config.json:",
            initialvalue=current_val if ok else "",
            parent=self
        )
        if new_pattern is None:
            return
        cfg_path = Path("config.json")
        existing = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.exists() else {}
        existing["regex"] = new_pattern
        cfg_path.write_text(json.dumps(existing, indent=2), encoding="utf-8")
        self._refresh_config_label()
        self.card.status_label.config(text="Status: Updated 'regex' in config.json.", fg="#2563EB")

    def _load_pdf_from_path(self, file_path: str, auto_extract: bool = False):
        file_path = file_path.strip()
        content_dir = Path("content")
        candidate = Path(file_path)

        if not candidate.exists() and (content_dir / candidate.name).exists():
            candidate = content_dir / candidate.name
        if not candidate.exists() or not candidate.is_file():
            self.card.status_label.config(text=f"Status: Error — '{file_path}' was not found.", fg="#DC2626")
            return

        chosen = candidate.resolve()
        if content_dir.resolve() in chosen.parents:
            self.stored_folder = str(chosen.parent)
            self.stored_pdf_name = chosen.name
            self._enable_loaded_state(chosen.name, f"Ready ('{chosen.name}' in '{chosen.parent.name}/').")
        else:
            ok, msg, saved_path = store_pdf_in_content(str(chosen), "content")
            if ok and saved_path:
                self.stored_folder = "content"
                self.stored_pdf_name = saved_path.name
                self._enable_loaded_state(saved_path.name, msg)
            else:
                self.card.status_label.config(text=f"Status: {msg}", fg="#DC2626")
                return

        if auto_extract:
            self.run_full_extraction()

    def _enable_loaded_state(self, filename: str, status_msg: str):
        self.card.file_label.config(text=filename, font=("Segoe UI", 11, "bold"))
        self.card.extract_all_btn.config(state="normal")
        self.card.extract_btn.config(state="normal")
        self.card.db_btn.config(state="normal")
        self.card.clear_btn.config(state="normal")
        self.card.status_label.config(text=f"Status: {status_msg}", fg="#2563EB")

    def upload_pdf(self):
        self.clear_screen()
        content_dir = Path("content")
        start_dir = str(content_dir.resolve()) if content_dir.exists() else "."
        file_path = filedialog.askopenfilename(
            initialdir=start_dir,
            title="Select a PDF File",
            filetypes=[("PDF Documents", "*.pdf")]
        )
        if file_path:
            self._load_pdf_from_path(file_path, auto_extract=False)

    def _get_valid_page(self) -> tuple[bool, int | None]:
        raw = self.page_var.get().strip()
        if not raw:
            return True, None
        if not raw.isdigit() or int(raw) < 1:
            self.card.status_label.config(text="Status: Error — Enter a valid positive page number (e.g., 1, 2).", fg="#DC2626")
            return False, None
        return True, int(raw)

    def run_full_extraction(self):
        if not self.stored_pdf_name:
            return
        ok_page, target_page = self._get_valid_page()
        if not ok_page:
            return

        self.card.result_frame.pack_forget()
        self.card.status_label.config(text="Status: Extracting all text to .txt, please wait...", fg="#D97706")
        self.update()

        ok, msg, out_path = extract_pdf_to_output(
            self.stored_pdf_name,
            folder_path=self.stored_folder,
            page_number=target_page,
            use_regex=False
        )
        if ok and out_path:
            self.output_file_path = out_path
            self.card.status_label.config(text=f"Status: {msg}", fg="#059669")
            self.card.output_name_label.config(text=f"📄 {out_path.name}")
            self.card.result_frame.pack(fill="x", padx=36)
        else:
            self.card.status_label.config(text=f"Status: {msg}", fg="#DC2626")

    def run_extraction(self):
        if not self.stored_pdf_name:
            return
        ok_page, target_page = self._get_valid_page()
        if not ok_page:
            return

        self.card.result_frame.pack_forget()
        self.card.status_label.config(text="Status: Extracting matching content to .txt, please wait...", fg="#D97706")
        self.update()

        ok, msg, out_path = extract_pdf_to_output(
            self.stored_pdf_name,
            folder_path=self.stored_folder,
            page_number=target_page,
            use_regex=True,
            config_path="config.json"
        )
        self._refresh_config_label()

        if ok and out_path:
            self.output_file_path = out_path
            self.card.status_label.config(text=f"Status: {msg}", fg="#059669")
            self.card.output_name_label.config(text=f"📄 {out_path.name}")
            self.card.result_frame.pack(fill="x", padx=36)
        else:
            self.card.status_label.config(text=f"Status: {msg}", fg="#DC2626")

    def run_mysql_save(self):
        if not self.stored_pdf_name:
            return
        ok_page, target_page = self._get_valid_page()
        if not ok_page:
            return

        subject = self.subject_var.get().strip() or "All Subjects"
        chapter = self.chapter_var.get().strip() or "All Chapters"

        if not subject or not chapter:
            self.card.status_label.config(text="Status: Error — Please enter both Subject Name and Chapter Name.", fg="#DC2626")
            return

        self.card.status_label.config(text="Status: Parsing questions & saving to MySQL, please wait...", fg="#D97706")
        self.update()

        ok, msg, questions = parse_questions_from_pdf(
            self.stored_pdf_name,
            subject_name=subject,
            chapter_name=chapter,
            folder_path=self.stored_folder,
            page_number=target_page,
            config_path="config.json"
        )
        if not ok:
            self.card.status_label.config(text=f"Status: {msg}", fg="#DC2626")
            return

        # Project 8: Save polymorphic Question objects via QuestionStoreInterface
        store: QuestionStoreInterface = MySQLQuestionStore(config_path="config.json")
        db_ok, db_msg = store.save_batch(questions)
        self.card.status_label.config(text=f"Status: {db_msg}", fg="#059669" if db_ok else "#DC2626")

    def clear_screen(self):
        self.stored_pdf_name = None
        self.stored_folder = "content"
        self.output_file_path = None
        self.page_var.set("")
        self._build_ui()
