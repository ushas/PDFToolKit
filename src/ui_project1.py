import tkinter as tk
from tkinter import filedialog
from pathlib import Path
from src.extractor import store_pdf_in_content, extract_pdf_to_output


class Project1Frame(tk.Frame):
    """UI screen for Project 1: Single PDF Selection/Upload from 'content/' & Extraction."""

    def __init__(self, parent, open_viewer_callback):
        super().__init__(parent, bg="#F8FAFC")
        self.open_viewer = open_viewer_callback
        self.stored_pdf_name: str | None = None
        self.output_file_path: Path | None = None
        self._build_ui()

    def _build_ui(self):
        for w in self.winfo_children():
            w.destroy()

        card = tk.Frame(self, bg="#FFFFFF", bd=1, relief="solid", highlightbackground="#E2E8F0", highlightthickness=1)
        card.place(relx=0.5, rely=0.5, anchor="center", width=680, height=460)

        tk.Label(card, text="Single PDF Text Extractor", font=("Segoe UI", 20, "bold"), bg="#FFFFFF", fg="#0F172A").pack(pady=(28, 4))
        tk.Label(card, text="Browse /content to select or upload a PDF and extract its text content", font=("Segoe UI", 10), bg="#FFFFFF", fg="#64748B").pack(pady=(0, 24))

        # File Selection Bar
        upload_frame = tk.Frame(card, bg="#F1F5F9", padx=18, pady=14)
        upload_frame.pack(fill="x", padx=40)

        self.file_label = tk.Label(
            upload_frame,
            text=self.stored_pdf_name if self.stored_pdf_name else "No PDF file selected",
            font=("Segoe UI", 11, "bold" if self.stored_pdf_name else "normal"),
            bg="#F1F5F9", fg="#334155", anchor="w", width=38
        )
        self.file_label.pack(side="left", padx=(0, 10))

        tk.Button(
            upload_frame, text="Browse / Upload PDF", font=("Segoe UI", 10, "bold"),
            bg="#2563EB", fg="#FFFFFF", relief="flat", padx=16, pady=7, cursor="hand2",
            command=self.upload_pdf
        ).pack(side="right")

        # Extract & Clear Action Buttons
        btn_row = tk.Frame(card, bg="#FFFFFF")
        btn_row.pack(pady=(24, 14))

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
        self.status_label = tk.Label(card, text="Status: Waiting for PDF selection from /content...", font=("Segoe UI", 11), bg="#FFFFFF", fg="#64748B", width=64)
        self.status_label.pack(pady=(0, 16))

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

    def upload_pdf(self):
        self.clear_screen()
        content_dir = Path("content")
        start_dir = str(content_dir.resolve()) if content_dir.exists() else "."

        file_path = filedialog.askopenfilename(
            initialdir=start_dir,
            title="Select a PDF File from /content",
            filetypes=[("PDF Documents", "*.pdf")]
        )
        if not file_path:
            return

        success, msg, saved_path = store_pdf_in_content(file_path, "content")
        if success and saved_path:
            self.stored_pdf_name = saved_path.name
            self.file_label.config(text=saved_path.name, font=("Segoe UI", 11, "bold"))
            self.extract_btn.config(state="normal")
            self.clear_btn.config(state="normal")
            self.status_label.config(text=f"Status: {msg}", fg="#2563EB")
        else:
            self.status_label.config(text=f"Status: {msg}", fg="#DC2626")

    def run_extraction(self):
        if not self.stored_pdf_name:
            return
        self.result_frame.pack_forget()
        self.status_label.config(text="Status: Extracting text, please wait...", fg="#D97706")
        self.update()
        success, msg, out_path = extract_pdf_to_output(self.stored_pdf_name, "content")
        if success and out_path:
            self.output_file_path = out_path
            self.status_label.config(text=f"Status: {msg}", fg="#059669")
            self.output_name_label.config(text=f"📄 {out_path.name}")
            self.result_frame.pack(fill="x", padx=40)
        else:
            self.status_label.config(text=f"Status: {msg}", fg="#DC2626")

    def clear_screen(self):
        self.stored_pdf_name = None
        self.output_file_path = None
        self._build_ui()
