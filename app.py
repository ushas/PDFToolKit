import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path
from src.extractor import extract_pdf_to_text


class PDFExtractorApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("PDF Toolkit — Text Extractor")
        self.root.geometry("540x400")
        self.root.resizable(False, False)
        self.root.configure(bg="#F8FAFC")

        self.selected_pdf_path: str | None = None
        self.output_file_path: Path | None = None

        self._build_main_ui()

    def _build_main_ui(self):
        # Clear any existing widgets (used when returning from file viewer)
        for widget in self.root.winfo_children():
            widget.destroy()

        # Main Card Container
        card = tk.Frame(self.root, bg="#FFFFFF", bd=1, relief="solid", highlightbackground="#E2E8F0", highlightthickness=1)
        card.place(relx=0.5, rely=0.5, anchor="center", width=480, height=340)

        # Header
        tk.Label(
            card, text="PDF Text Extractor", font=("Segoe UI", 18, "bold"),
            bg="#FFFFFF", fg="#0F172A"
        ).pack(pady=(24, 4))

        tk.Label(
            card, text="Upload a PDF document to extract its text content",
            font=("Segoe UI", 10), bg="#FFFFFF", fg="#64748B"
        ).pack(pady=(0, 20))

        # Upload Section
        upload_frame = tk.Frame(card, bg="#F1F5F9", padx=15, pady=12)
        upload_frame.pack(fill="x", padx=30)

        self.file_label = tk.Label(
            upload_frame,
            text=Path(self.selected_pdf_path).name if self.selected_pdf_path else "No PDF file selected",
            font=("Segoe UI", 10, "bold" if self.selected_pdf_path else "normal"),
            bg="#F1F5F9", fg="#334155", anchor="w", width=32
        )
        self.file_label.pack(side="left", padx=(0, 10))

        upload_btn = tk.Button(
            upload_frame, text="Upload PDF", font=("Segoe UI", 9, "bold"),
            bg="#2563EB", fg="#FFFFFF", activebackground="#1D4ED8", activeforeground="#FFFFFF",
            relief="flat", padx=12, pady=6, cursor="hand2", command=self.upload_pdf
        )
        upload_btn.pack(side="right")

        # Extract Action Button
        self.extract_btn = tk.Button(
            card, text="Extract Content to Text", font=("Segoe UI", 10, "bold"),
            bg="#0F172A", fg="#FFFFFF", activebackground="#334155", activeforeground="#FFFFFF",
            relief="flat", padx=20, pady=10, cursor="hand2",
            state="normal" if self.selected_pdf_path else "disabled",
            command=self.run_extraction
        )
        self.extract_btn.pack(pady=(20, 12))

        # Status Label
        self.status_label = tk.Label(
            card, text="Status: Waiting for PDF upload...",
            font=("Segoe UI", 10), bg="#FFFFFF", fg="#64748B"
        )
        self.status_label.pack(pady=(0, 15))

        # Output File Result Frame (Hidden until extraction succeeds)
        self.result_frame = tk.Frame(card, bg="#ECFDF5", padx=15, pady=10, highlightbackground="#A7F3D0", highlightthickness=1)

        self.output_name_label = tk.Label(
            self.result_frame, text="output.txt", font=("Segoe UI", 10, "bold"),
            bg="#ECFDF5", fg="#065F46"
        )
        self.output_name_label.pack(side="left")

        open_btn = tk.Button(
            self.result_frame, text="Open File", font=("Segoe UI", 9, "bold"),
            bg="#059669", fg="#FFFFFF", activebackground="#047857", activeforeground="#FFFFFF",
            relief="flat", padx=14, pady=4, cursor="hand2", command=self.open_output_viewer
        )
        open_btn.pack(side="right")

        # Restore result bar if returning from viewer after a completed extraction
        if self.output_file_path and self.output_file_path.exists():
            self.status_label.config(text="Status: Extraction complete!", fg="#059669")
            self.output_name_label.config(text=f"📄 {self.output_file_path.name}")
            self.result_frame.pack(fill="x", padx=30)

    def upload_pdf(self):
        file_path = filedialog.askopenfilename(
            title="Select a PDF File",
            filetypes=[("PDF Documents", "*.pdf")]
        )
        if file_path:
            self.selected_pdf_path = file_path
            self.output_file_path = None
            self.file_label.config(text=Path(file_path).name, font=("Segoe UI", 10, "bold"))
            self.extract_btn.config(state="normal")
            self.status_label.config(text="Status: Ready to extract.", fg="#2563EB")
            self.result_frame.pack_forget()

    def run_extraction(self):
        if not self.selected_pdf_path:
            return

        self.status_label.config(text="Status: Extracting text...", fg="#D97706")
        self.root.update_idletasks()

        success, message, out_path = extract_pdf_to_text(self.selected_pdf_path, output_folder="content")

        if success and out_path:
            self.output_file_path = out_path
            self.status_label.config(text=f"Status: {message}", fg="#059669")
            self.output_name_label.config(text=f"📄 {out_path.name}")
            self.result_frame.pack(fill="x", padx=30)
        else:
            self.status_label.config(text=f"Status: {message}", fg="#DC2626")
            self.result_frame.pack_forget()

    def open_output_viewer(self):
        """Switches the window to a clean text viewer with a Close button to return."""
        if not self.output_file_path or not self.output_file_path.exists():
            messagebox.showerror("File Not Found", "output.txt could not be found.")
            return

        try:
            content = self.output_file_path.read_text(encoding="utf-8")
        except Exception as e:
            messagebox.showerror("Read Error", f"Could not read file: {e}")
            return

        # Clear main UI and render the File Viewer view
        for widget in self.root.winfo_children():
            widget.destroy()

        top_bar = tk.Frame(self.root, bg="#0F172A", height=48, padx=16)
        top_bar.pack(fill="x")
        top_bar.pack_propagate(False)

        tk.Label(
            top_bar, text=f"Viewing: {self.output_file_path.name}",
            font=("Segoe UI", 11, "bold"), bg="#0F172A", fg="#FFFFFF"
        ).pack(side="left", pady=10)

        close_btn = tk.Button(
            top_bar, text="✕ Close File", font=("Segoe UI", 9, "bold"),
            bg="#EF4444", fg="#FFFFFF", activebackground="#DC2626", activeforeground="#FFFFFF",
            relief="flat", padx=12, pady=4, cursor="hand2",
            command=self._build_main_ui  # Returns directly to the original UI
        )
        close_btn.pack(side="right", pady=10)

        # Scrollable Text Area
        text_frame = tk.Frame(self.root, bg="#FFFFFF", padx=12, pady=12)
        text_frame.pack(fill="both", expand=True)

        scrollbar = tk.Scrollbar(text_frame)
        scrollbar.pack(side="right", fill="y")

        text_box = tk.Text(
            text_frame, wrap="word", font=("Consolas", 10),
            bg="#FFFFFF", fg="#1E293B", relief="flat", yscrollcommand=scrollbar.set
        )
        text_box.insert("1.0", content)
        text_box.config(state="disabled")  # Make read-only
        text_box.pack(fill="both", expand=True)

        scrollbar.config(command=text_box.yview)


if __name__ == "__main__":
    root = tk.Tk()
    app = PDFExtractorApp(root)
    root.mainloop()
