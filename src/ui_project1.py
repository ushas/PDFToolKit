import tkinter as tk
from tkinter import filedialog
from pathlib import Path
from src.extractor import store_pdf_in_content, extract_pdf_to_output

class Project1Frame(tk.Frame):
    """UI screen for Project 1 & Project 3: Single PDF + Optional Specific Page Extraction. Using UI and Command Line"""

    def __init__(self, parent, open_viewer_callback, default_pdf: str = "", default_page: str = ""):
        super().__init__(parent, bg="#F8FAFC")
        self.open_viewer = open_viewer_callback
        self.stored_pdf_name: str | None = None
        self.stored_folder: str = "content"
        self.output_file_path: Path | None = None
        self.page_var = tk.StringVar(value=default_page)
        self._build_ui()

        # Automatically load & extract if a PDF path/filename was passed from the command prompt
        if default_pdf:
            self._load_pdf_from_path(default_pdf, auto_extract=True)

    def _build_ui(self):
        for w in self.winfo_children():
            w.destroy()

        card = tk.Frame(self, bg="#FFFFFF", bd=1, relief="solid", highlightbackground="#E2E8F0", highlightthickness=1)
        card.place(relx=0.5, rely=0.5, anchor="center", width=760, height=500)

        tk.Label(card, text="Single PDF & Page Text Extractor", font=("Segoe UI", 20, "bold"), bg="#FFFFFF", fg="#0F172A").pack(pady=(26, 4))
        tk.Label(card, text="Browse /content (or a sub-folder) to select a PDF and extract all pages or a specific page", font=("Segoe UI", 10), bg="#FFFFFF", fg="#64748B").pack(pady=(0, 20))

        # File Selection Bar
        upload_frame = tk.Frame(card, bg="#F1F5F9", padx=18, pady=14)
        upload_frame.pack(fill="x", padx=40)

        self.file_label = tk.Label(
            upload_frame,
            text=self.stored_pdf_name if self.stored_pdf_name else "No PDF file selected",
            font=("Segoe UI", 11, "bold" if self.stored_pdf_name else "normal"),
            bg="#F1F5F9", fg="#334155", anchor="w", width=42
        )
        self.file_label.pack(side="left", padx=(0, 10))

        tk.Button(
            upload_frame, text="Browse / Upload PDF", font=("Segoe UI", 10, "bold"),
            bg="#2563EB", fg="#FFFFFF", relief="flat", padx=16, pady=7, cursor="hand2",
            command=self.upload_pdf
        ).pack(side="right")

        # Page Number Input Row
        page_frame = tk.Frame(card, bg="#F8FAFC", padx=18, pady=10, highlightbackground="#E2E8F0", highlightthickness=1)
        page_frame.pack(fill="x", padx=40, pady=(14, 0))

        tk.Label(page_frame, text="Page Number (optional):", font=("Segoe UI", 10, "bold"), bg="#F8FAFC", fg="#0F172A").pack(side="left")

        self.page_entry = tk.Entry(page_frame, textvariable=self.page_var, font=("Consolas", 11), width=10, justify="center", relief="solid", bd=1)
        self.page_entry.pack(side="left", padx=(10, 12))

        tk.Label(page_frame, text="Leave blank to extract all pages, or enter a page # (e.g., 1, 2, 3)", font=("Segoe UI", 9), bg="#F8FAFC", fg="#64748B").pack(side="left")

        # Extract & Clear Action Buttons
        btn_row = tk.Frame(card, bg="#FFFFFF")
        btn_row.pack(pady=(20, 14))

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
        self.status_label = tk.Label(card, text="Status: Waiting for PDF selection...", font=("Segoe UI", 11), bg="#FFFFFF", fg="#64748B", width=72)
        self.status_label.pack(pady=(0, 14))

        # Result Bar with Open File Button
        self.result_frame = tk.Frame(card, bg="#ECFDF5", padx=18, pady=12, highlightbackground="#A7F3D0", highlightthickness=1)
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

    def _load_pdf_from_path(self, file_path: str, auto_extract: bool = False):
        """Loads a PDF from either a full path or a filename inside 'content/'."""
        content_dir = Path("content")
        candidate = Path(file_path)

        # If user passed just a filename (e.g., "Chemistry Questions.pdf"), look inside 'content/' first
        if not candidate.exists() and (content_dir / candidate.name).exists():
            candidate = content_dir / candidate.name

        if not candidate.exists() or not candidate.is_file():
            self.status_label.config(text=f"Status: Error — '{file_path}' was not found.", fg="#DC2626")
            return

        chosen = candidate.resolve()
        base_content = content_dir.resolve()

        # If inside /content or any sub-folder of /content, use its current folder directly
        if base_content in chosen.parents:
            self.stored_folder = str(chosen.parent)
            self.stored_pdf_name = chosen.name
            self.file_label.config(text=chosen.name, font=("Segoe UI", 11, "bold"))
            self.extract_btn.config(state="normal")
            self.clear_btn.config(state="normal")
            self.status_label.config(text=f"Status: Ready ('{chosen.name}' in '{chosen.parent.name}/').", fg="#2563EB")
        else:
            # Otherwise copy external PDF into /content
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
        wait_msg = f"Status: Extracting page {target_page}, please wait..." if target_page else "Status: Extracting all pages, please wait..."
        self.status_label.config(text=wait_msg, fg="#D97706")
        self.update()

        success, message, out_path = extract_pdf_to_output(
            self.stored_pdf_name,
            folder_path=self.stored_folder,
            page_number=target_page
        )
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
