import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path
from src.extractor import store_pdf_in_content, extract_pdf_to_output

class PDFExtractorApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("PDF Toolkit — Text Extractor")
        self.root.geometry("720x520")
        self.root.resizable(False, False)
        self.root.configure(bg="#F8FAFC")

        self.stored_pdf_name: str | None = None
        self.output_file_path: Path | None = None

        self._build_main_ui()

    def _build_main_ui(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        card = tk.Frame(self.root, bg="#FFFFFF", bd=1, relief="solid", highlightbackground="#E2E8F0", highlightthickness=1)
        card.place(relx=0.5, rely=0.5, anchor="center", width=640, height=440)

        # Header
        tk.Label(
            card, text="PDF Text Extractor", font=("Segoe UI", 22, "bold"),
            bg="#FFFFFF", fg="#0F172A"
        ).pack(pady=(30, 6))

        tk.Label(
            card, text="Upload a PDF to store it in /content and extract its text content",
            font=("Segoe UI", 11), bg="#FFFFFF", fg="#64748B"
        ).pack(pady=(0, 26))

        # Upload Bar
        upload_frame = tk.Frame(card, bg="#F1F5F9", padx=18, pady=15)
        upload_frame.pack(fill="x", padx=40)

        self.file_label = tk.Label(
            upload_frame,
            text=self.stored_pdf_name if self.stored_pdf_name else "No PDF file uploaded",
            font=("Segoe UI", 11, "bold" if self.stored_pdf_name else "normal"),
            bg="#F1F5F9", fg="#334155", anchor="w", width=36
        )
        self.file_label.pack(side="left", padx=(0, 10))

        upload_btn = tk.Button(
            upload_frame, text="Upload PDF", font=("Segoe UI", 10, "bold"),
            bg="#2563EB", fg="#FFFFFF", activebackground="#1D4ED8", activeforeground="#FFFFFF",
            relief="flat", padx=16, pady=7, cursor="hand2", command=self.upload_pdf
        )
        upload_btn.pack(side="right")

        # Action Buttons Row (Extract + Clear Screen)
        btn_row = tk.Frame(card, bg="#FFFFFF")
        btn_row.pack(pady=(26, 16))

        self.extract_btn = tk.Button(
            btn_row, text="Extract Content to Text", font=("Segoe UI", 11, "bold"),
            bg="#0F172A", fg="#FFFFFF", activebackground="#334155", activeforeground="#FFFFFF",
            relief="flat", padx=22, pady=11, cursor="hand2",
            state="normal" if self.stored_pdf_name else "disabled",
            command=self.run_extraction
        )
        self.extract_btn.pack(side="left", padx=(0, 12))

        self.clear_btn = tk.Button(
            btn_row, text="Clear Screen", font=("Segoe UI", 11, "bold"),
            bg="#E2E8F0", fg="#334155", activebackground="#CBD5E1", activeforeground="#0F172A",
            relief="flat", padx=18, pady=11, cursor="hand2",
            state="normal" if self.stored_pdf_name else "disabled",
            command=self.clear_screen
        )
        self.clear_btn.pack(side="left")

        # Status Label (Fixed width so text never overlaps on redraw)
        self.status_label = tk.Label(
            card, text="Status: Waiting for PDF upload...",
            font=("Segoe UI", 11), bg="#FFFFFF", fg="#64748B", width=62, anchor="center"
        )
        self.status_label.pack(pady=(0, 18))

        # Result Bar (Extracted .txt file + Open File button)
        self.result_frame = tk.Frame(card, bg="#ECFDF5", padx=18, pady=12, highlightbackground="#A7F3D0", highlightthickness=1)

        self.output_name_label = tk.Label(
            self.result_frame, text="", font=("Segoe UI", 11, "bold"),
            bg="#ECFDF5", fg="#065F46"
        )
        self.output_name_label.pack(side="left")

        open_btn = tk.Button(
            self.result_frame, text="Open File", font=("Segoe UI", 10, "bold"),
            bg="#059669", fg="#FFFFFF", activebackground="#047857", activeforeground="#FFFFFF",
            relief="flat", padx=16, pady=5, cursor="hand2", command=self.open_output_viewer
        )
        open_btn.pack(side="right")

        # Restore state if returning from viewer
        if self.output_file_path and self.output_file_path.exists():
            self.status_label.config(text=f"Status: Extracted to '{self.output_file_path.name}'.", fg="#059669")
            self.output_name_label.config(text=f"📄 {self.output_file_path.name}")
            self.result_frame.pack(fill="x", padx=40)

    def upload_pdf(self):
        """Automatically clears the screen first, then stores the newly selected PDF."""
        self.clear_screen()

        file_path = filedialog.askopenfilename(
            title="Select a PDF File",
            filetypes=[("PDF Documents", "*.pdf")]
        )
        if not file_path:
            return

        success, message, saved_path = store_pdf_in_content(file_path, folder_path="content")

        if success and saved_path:
            self.stored_pdf_name = saved_path.name
            self.output_file_path = None
            self.file_label.config(text=saved_path.name, font=("Segoe UI", 11, "bold"))
            self.extract_btn.config(state="normal")
            self.clear_btn.config(state="normal")
            self.status_label.config(text=f"Status: {message}", fg="#2563EB")
        else:
            self.status_label.config(text=f"Status: {message}", fg="#DC2626")

    def run_extraction(self):
        """Reads the stored PDF from 'content' and writes to a new unique .txt file."""
        if not self.stored_pdf_name:
            return

        self.result_frame.pack_forget()
        self.status_label.config(text="Status: Extracting text, please wait...", fg="#D97706")
        self.root.update()  # Forces full clean repaint before OCR runs

        success, message, out_path = extract_pdf_to_output(self.stored_pdf_name, folder_path="content")

        if success and out_path:
            self.output_file_path = out_path
            self.status_label.config(text=f"Status: {message}", fg="#059669")
            self.output_name_label.config(text=f"📄 {out_path.name}")
            self.result_frame.pack(fill="x", padx=40)
        else:
            self.status_label.config(text=f"Status: {message}", fg="#DC2626")

    def clear_screen(self):
        """Resets the UI back to its clean initial state."""
        self.stored_pdf_name = None
        self.output_file_path = None
        self._build_main_ui()

    def open_output_viewer(self):
        if not self.output_file_path or not self.output_file_path.exists():
            messagebox.showerror("File Not Found", "Extracted text file is not available.")
            return

        try:
            content = self.output_file_path.read_text(encoding="utf-8")
        except Exception as e:
            messagebox.showerror("Read Error", f"Could not read file: {e}")
            return

        for widget in self.root.winfo_children():
            widget.destroy()

        top_bar = tk.Frame(self.root, bg="#0F172A", height=54, padx=20)
        top_bar.pack(fill="x")
        top_bar.pack_propagate(False)

        tk.Label(
            top_bar, text=f"Viewing: {self.output_file_path.name}",
            font=("Segoe UI", 12, "bold"), bg="#0F172A", fg="#FFFFFF"
        ).pack(side="left", pady=12)

        close_btn = tk.Button(
            top_bar, text="✕ Close File", font=("Segoe UI", 10, "bold"),
            bg="#EF4444", fg="#FFFFFF", activebackground="#DC2626", activeforeground="#FFFFFF",
            relief="flat", padx=14, pady=5, cursor="hand2",
            command=self._build_main_ui
        )
        close_btn.pack(side="right", pady=12)

        text_frame = tk.Frame(self.root, bg="#FFFFFF", padx=16, pady=16)
        text_frame.pack(fill="both", expand=True)

        scrollbar = tk.Scrollbar(text_frame)
        scrollbar.pack(side="right", fill="y")

        text_box = tk.Text(
            text_frame, wrap="word", font=("Consolas", 11),
            bg="#FFFFFF", fg="#1E293B", relief="flat", yscrollcommand=scrollbar.set
        )
        text_box.insert("1.0", content)
        text_box.config(state="disabled")
        text_box.pack(fill="both", expand=True)

        scrollbar.config(command=text_box.yview)

if __name__ == "__main__":
    root = tk.Tk()
    app = PDFExtractorApp(root)
    root.mainloop()
