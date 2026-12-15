import json
import tkinter as tk
from tkinter import filedialog, simpledialog
from pathlib import Path
from src.extractor import store_pdf_in_content, extract_pdf_to_output, load_regex_from_config

class Project1Frame(tk.Frame):
    """UI screen for Project 1, 3 & 4: Single PDF + Page Filter + Config Regex Extraction."""

    def __init__(self, parent, open_viewer_callback, default_pdf: str = "", default_page: str = ""):
        super().__init__(parent, bg="#F8FAFC")
        self.open_viewer = open_viewer_callback
        self.stored_pdf_name: str | None = None
        self.stored_folder: str = "content"
        self.output_file_path: Path | None = None
        self.page_var = tk.StringVar(value=default_page)
        self.use_regex_var = tk.BooleanVar(value=True)
        self._build_ui()

        if default_pdf:
            self._load_pdf_from_path(default_pdf, auto_extract=True)

    def _get_config_preview(self) -> tuple[str, str]:
        ok, msg_or_pattern, _ = load_regex_from_config("config.json")
        if ok:
            return f"Active Regex: {msg_or_pattern}", "#0F172A"
        return msg_or_pattern, "#DC2626"

    def _build_ui(self):
        for w in self.winfo_children():
            w.destroy()

        card = tk.Frame(self, bg="#FFFFFF", bd=1, relief="solid", highlightbackground="#E2E8F0", highlightthickness=1)
        card.place(relx=0.5, rely=0.5, anchor="center", width=780, height=540)

        tk.Label(card, text="PDF Text & Regex Extractor", font=("Segoe UI", 20, "bold"), bg="#FFFFFF", fg="#0F172A").pack(pady=(22, 4))
        tk.Label(card, text="Extract all text, a specific page, or content matching the regular expression in config.json", font=("Segoe UI", 10), bg="#FFFFFF", fg="#64748B").pack(pady=(0, 18))

        # File Selection Bar
        upload_frame = tk.Frame(card, bg="#F1F5F9", padx=18, pady=12)
        upload_frame.pack(fill="x", padx=40)

        self.file_label = tk.Label(
            upload_frame,
            text=self.stored_pdf_name if self.stored_pdf_name else "No PDF file selected",
            font=("Segoe UI", 11, "bold" if self.stored_pdf_name else "normal"),
            bg="#F1F5F9", fg="#334155", anchor="w", width=44
        )
        self.file_label.pack(side="left", padx=(0, 10))

        tk.Button(
            upload_frame, text="Browse / Upload PDF", font=("Segoe UI", 10, "bold"),
            bg="#2563EB", fg="#FFFFFF", relief="flat", padx=16, pady=6, cursor="hand2",
            command=self.upload_pdf
        ).pack(side="right")

        # Project 3: Page Number Input Row
        page_frame = tk.Frame(card, bg="#F8FAFC", padx=18, pady=9, highlightbackground="#E2E8F0", highlightthickness=1)
        page_frame.pack(fill="x", padx=40, pady=(12, 0))

        tk.Label(page_frame, text="Page Number (optional):", font=("Segoe UI", 10, "bold"), bg="#F8FAFC", fg="#0F172A").pack(side="left")
        tk.Entry(page_frame, textvariable=self.page_var, font=("Consolas", 11), width=8, justify="center", relief="solid", bd=1).pack(side="left", padx=(10, 12))
        tk.Label(page_frame, text="Leave blank for all pages, or enter a page # (e.g., 1, 2)", font=("Segoe UI", 9), bg="#F8FAFC", fg="#64748B").pack(side="left")

        # Project 4: Config Regex Row
        cfg_frame = tk.Frame(card, bg="#F8FAFC", padx=18, pady=9, highlightbackground="#E2E8F0", highlightthickness=1)
        cfg_frame.pack(fill="x", padx=40, pady=(10, 0))

        # tk.Checkbutton(
        #     cfg_frame, text="Use config.json regex", variable=self.use_regex_var,
        #     font=("Segoe UI", 10, "bold"), bg="#F8FAFC", fg="#0F172A",
        #     activebackground="#F8FAFC", cursor="hand2", command=self._refresh_config_label
        # ).pack(side="left")

        preview_text, preview_color = self._get_config_preview()
        self.regex_label = tk.Label(cfg_frame, text=preview_text, font=("Consolas", 9), bg="#F8FAFC", fg=preview_color, width=38, anchor="w")
        self.regex_label.pack(side="left", padx=(12, 8))

        tk.Button(
            cfg_frame, text="Edit Regex", font=("Segoe UI", 9, "bold"),
            bg="#475569", fg="#FFFFFF", relief="flat", padx=10, pady=4, cursor="hand2",
            command=self.edit_config_regex
        ).pack(side="right")

        # Extract & Clear Action Buttons
        btn_row = tk.Frame(card, bg="#FFFFFF")
        btn_row.pack(pady=(18, 12))

        self.extract_btn = tk.Button(
            btn_row, text="Extract Content to Text", font=("Segoe UI", 11, "bold"),
            bg="#0F172A", fg="#FFFFFF", relief="flat", padx=22, pady=10, cursor="hand2",
            state="normal" if self.stored_pdf_name else "disabled", command=self.run_extraction
        )
        self.extract_btn.pack(side="left", padx=(0, 12))

        self.clear_btn = tk.Button(
            btn_row, text="Clear Screen", font=("Segoe UI", 11, "bold"),
            bg="#E2E8F0", fg="#334155", relief="flat", padx=18, pady=10, cursor="hand2",
            state="normal" if self.stored_pdf_name else "disabled", command=self.clear_screen
        )
        self.clear_btn.pack(side="left")

        # Status Label
        self.status_label = tk.Label(card, text="Status: Waiting for PDF selection...", font=("Segoe UI", 10, "bold"), bg="#FFFFFF", fg="#64748B", width=78)
        self.status_label.pack(pady=(0, 12))

        # Result Bar with Open File Button
        self.result_frame = tk.Frame(card, bg="#ECFDF5", padx=18, pady=10, highlightbackground="#A7F3D0", highlightthickness=1)
        self.output_name_label = tk.Label(self.result_frame, text="", font=("Segoe UI", 11, "bold"), bg="#ECFDF5", fg="#065F46")
        self.output_name_label.pack(side="left")

        tk.Button(
            self.result_frame, text="Open File", font=("Segoe UI", 10, "bold"),
            bg="#059669", fg="#FFFFFF", relief="flat", padx=16, pady=5, cursor="hand2",
            command=lambda: self.open_viewer(self.output_file_path)
        ).pack(side="right")

        if self.output_file_path and self.output_file_path.exists():
            self.status_label.config(text=f"Status: Extracted to '{self.output_file_path.name}'.", fg="#059669")
            self.output_name_label.config(text=f"📄 {self.output_file_path.name}")
            self.result_frame.pack(fill="x", padx=40)

    def _refresh_config_label(self):
        if not self.use_regex_var.get():
            self.regex_label.config(text="Regex filter disabled (extracts full text)", fg="#64748B")
            return
        txt, col = self._get_config_preview()
        self.regex_label.config(text=txt, fg=col)

    def edit_config_regex(self):
        """Allows editing and saving the 'regex' value in config.json directly from the UI."""
        ok, current_val, _ = load_regex_from_config("config.json")
        initial = current_val if ok else ""

        new_pattern = simpledialog.askstring(
            "Edit config.json Regex",
            "Enter regular expression for key 'regex' in config.json:",
            initialvalue=initial,
            parent=self
        )
        if new_pattern is None:
            return

        Path("config.json").write_text(json.dumps({"regex": new_pattern}, indent=2), encoding="utf-8")
        self.use_regex_var.set(True)
        self._refresh_config_label()
        self.status_label.config(text="Status: Updated 'regex' in config.json.", fg="#2563EB")

    def _load_pdf_from_path(self, file_path: str, auto_extract: bool = False):
        content_dir = Path("content")
        candidate = Path(file_path)

        if not candidate.exists() and (content_dir / candidate.name).exists():
            candidate = content_dir / candidate.name

        if not candidate.exists() or not candidate.is_file():
            self.status_label.config(text=f"Status: Error — '{file_path}' was not found.", fg="#DC2626")
            return

        chosen = candidate.resolve()
        base_content = content_dir.resolve()

        if base_content in chosen.parents:
            self.stored_folder = str(chosen.parent)
            self.stored_pdf_name = chosen.name
            self.file_label.config(text=chosen.name, font=("Segoe UI", 11, "bold"))
            self.extract_btn.config(state="normal")
            self.clear_btn.config(state="normal")
            self.status_label.config(text=f"Status: Ready ('{chosen.name}' in '{chosen.parent.name}/').", fg="#2563EB")
        else:
            success, msg, saved_path = store_pdf_in_content(str(chosen), "content")
            if success and saved_path:
                self.stored_folder = "content"
                self.stored_pdf_name = saved_path.name
                self.file_label.config(text=saved_path.name, font=("Segoe UI", 11, "bold"))
                self.extract_btn.config(state="normal")
                self.clear_btn.config(state="normal")
                self.status_label.config(text=f"Status: {msg}", fg="#2563EB")
            else:
                self.status_label.config(text=f"Status: {msg}", fg="#DC2626")
                return

        if auto_extract:
            self.run_extraction()

    def upload_pdf(self):
        self.clear_screen()
        content_dir = Path("content")
        start_dir = str(content_dir.resolve()) if content_dir.exists() else "."

        file_path = filedialog.askopenfilename(
            initialdir=start_dir,
            title="Select a PDF File from /content or Sub-Folder",
            filetypes=[("PDF Documents", "*.pdf")]
        )
        if file_path:
            self._load_pdf_from_path(file_path, auto_extract=False)

    def run_extraction(self):
        if not self.stored_pdf_name:
            return

        raw_page = self.page_var.get().strip()
        target_page: int | None = None
        if raw_page:
            if not raw_page.isdigit() or int(raw_page) < 1:
                self.status_label.config(text="Status: Error — Please enter a valid positive page number (e.g., 1, 2).", fg="#DC2626")
                return
            target_page = int(raw_page)

        self.result_frame.pack_forget()
        self.status_label.config(text="Status: Extracting matching content, please wait...", fg="#D97706")
        self.update()

        success, message, out_path = extract_pdf_to_output(
            self.stored_pdf_name,
            folder_path=self.stored_folder,
            page_number=target_page,
            use_regex=self.use_regex_var.get(),
            config_path="config.json"
        )
        self._refresh_config_label()

        if success and out_path:
            self.output_file_path = out_path
            self.status_label.config(text=f"Status: {message}", fg="#059669")
            self.output_name_label.config(text=f"📄 {out_path.name}")
            self.result_frame.pack(fill="x", padx=40)
        else:
            self.status_label.config(text=f"Status: {message}", fg="#DC2626")

    def clear_screen(self):
        self.stored_pdf_name = None
        self.stored_folder = "content"
        self.output_file_path = None
        self.page_var.set("")
        self._build_ui()


