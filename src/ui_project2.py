import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path
from src.batch_extractor import scan_folder_tree_pdfs, extract_selected_pdfs
from src.ui_project2_cont import ResultsTableFrame

class Project2Frame(tk.Frame):
    """UI screen for Project 2: Dynamic Folder Selection, Tree Traversal & Selective Extraction."""

    def __init__(self, parent, open_viewer_callback):
        super().__init__(parent, bg="#F8FAFC")
        self.open_viewer = open_viewer_callback

        default_content = Path("content")
        self.target_dir: Path | None = default_content.resolve() if default_content.exists() and default_content.is_dir() else None

        self.pdf_items: list[tuple[Path, tk.BooleanVar]] = []
        self.generated_map: dict[Path, Path] = {}
        self.errors_map: dict[Path, str] = {}
        self.folder_notes: list[str] = []

        self._build_ui()

    def _get_target_display(self) -> str:
        if self.target_dir and self.target_dir.exists():
            return f"Active Folder: {self.target_dir.name}/"
        return "Active Folder: None (Please select a folder)"

    def _build_ui(self):
        for w in self.winfo_children():
            w.destroy()

        card = tk.Frame(self, bg="#FFFFFF", bd=1, relief="solid", highlightbackground="#E2E8F0", highlightthickness=1)
        card.place(relx=0.5, rely=0.5, anchor="center", width=820, height=560)

        tk.Label(card, text="Folder Tree PDF Extractor", font=("Segoe UI", 21, "bold"), bg="#FFFFFF", fg="#0F172A").pack(pady=(20, 2))
        tk.Label(card, text="Select a folder (or use default /content), traverse the folder tree, and extract selected PDFs", font=("Segoe UI", 10), bg="#FFFFFF", fg="#64748B").pack(pady=(0, 14))

        # Top Bar: Active Folder + Select Folder button only
        upload_bar = tk.Frame(card, bg="#F1F5F9", padx=18, pady=11)
        upload_bar.pack(fill="x", padx=36)

        self.folder_label = tk.Label(upload_bar, text=self._get_target_display(), font=("Segoe UI", 10, "bold"), bg="#F1F5F9", fg="#0F172A" if self.target_dir else "#DC2626", anchor="w")
        self.folder_label.pack(side="left")

        tk.Button(upload_bar, text="Select Folder", font=("Segoe UI", 9, "bold"), bg="#0284C7", fg="#FFFFFF", relief="flat", padx=16, pady=6, cursor="hand2", command=self.select_target_folder).pack(side="right")

        # Action Buttons: Traverse Folder Tree | Select All | Extract PDF | Clear Screen
        btn_row = tk.Frame(card, bg="#FFFFFF")
        btn_row.pack(pady=(14, 10))

        tk.Button(btn_row, text="Traverse Folder Tree", font=("Segoe UI", 10, "bold"), bg="#475569", fg="#FFFFFF", relief="flat", padx=18, pady=9, cursor="hand2", command=self.traverse_tree).pack(side="left", padx=(0, 10))

        self.select_all_btn = tk.Button(btn_row, text="Select All", font=("Segoe UI", 10, "bold"), bg="#2563EB", fg="#FFFFFF", relief="flat", padx=16, pady=9, cursor="hand2", state="normal" if self.pdf_items else "disabled", command=self.select_all_pdfs)
        self.select_all_btn.pack(side="left", padx=(0, 10))

        self.extract_btn = tk.Button(btn_row, text="Extract PDF", font=("Segoe UI", 10, "bold"), bg="#0F172A", fg="#FFFFFF", relief="flat", padx=22, pady=9, cursor="hand2", state="normal" if self.pdf_items else "disabled", command=self.extract_checked_pdfs)
        self.extract_btn.pack(side="left", padx=(0, 10))

        tk.Button(btn_row, text="Clear Screen", font=("Segoe UI", 10, "bold"), bg="#E2E8F0", fg="#334155", relief="flat", padx=16, pady=9, cursor="hand2", command=self.clear_screen).pack(side="left")

        # Status Label
        initial_status = f"Status: Defaulted to '{self.target_dir.name}/'. Click 'Traverse Folder Tree' or choose another folder." if self.target_dir else "Status: 'content/' folder not found. Please select a folder from the browser first."
        self.status_label = tk.Label(card, text=initial_status, font=("Segoe UI", 10, "bold"), bg="#FFFFFF", fg="#64748B" if self.target_dir else "#DC2626", width=82)
        self.status_label.pack(pady=(2, 10))

        # Two-Column Table Header & Scrollable Body
        header_row = tk.Frame(card, bg="#E2E8F0", padx=12, pady=8)
        header_row.pack(fill="x", padx=36)
        tk.Label(header_row, text="PDF File (Select to Extract)", font=("Segoe UI", 10, "bold"), bg="#E2E8F0", fg="#0F172A", width=42, anchor="w").pack(side="left")
        tk.Label(header_row, text="Generated Output File", font=("Segoe UI", 10, "bold"), bg="#E2E8F0", fg="#0F172A", anchor="w").pack(side="left", padx=(10, 0))

        self.table = ResultsTableFrame(card, self.open_viewer)
        self.table.pack(fill="both", expand=True, padx=36, pady=(0, 22))
        self.table.render(self.target_dir, self.pdf_items, self.generated_map, self.errors_map, self.folder_notes)

    def _ensure_target_folder(self) -> bool:
        if self.target_dir is None or not self.target_dir.exists():
            default_content = Path("content")
            if default_content.exists() and default_content.is_dir():
                self.target_dir = default_content.resolve()
                self.folder_label.config(text=self._get_target_display(), fg="#0F172A")
                return True
            msg = "No folder selected and '/content' folder is missing. Please select a folder from the browser before traversing or extracting."
            self.status_label.config(text=f"Status: {msg}", fg="#DC2626")
            messagebox.showwarning("Folder Required", msg)
            return False
        return True

    def select_target_folder(self):
        start_dir = str(self.target_dir) if self.target_dir and self.target_dir.exists() else "."
        chosen_dir = filedialog.askdirectory(initialdir=start_dir, title="Select Folder to Traverse")
        if not chosen_dir:
            return
        self.target_dir = Path(chosen_dir).resolve()
        self.pdf_items, self.generated_map, self.errors_map, self.folder_notes = [], {}, {}, []
        self.select_all_btn.config(state="disabled")
        self.extract_btn.config(state="disabled")
        self.folder_label.config(text=self._get_target_display(), fg="#0F172A")
        self.status_label.config(text=f"Status: Selected folder '{self.target_dir.name}/'. Click 'Traverse Folder Tree' to list PDFs.", fg="#2563EB")
        self.table.render(self.target_dir, self.pdf_items, self.generated_map, self.errors_map, self.folder_notes)

    def traverse_tree(self):
        if not self._ensure_target_folder():
            return
        ok, notes, discovered_pdfs = scan_folder_tree_pdfs(self.target_dir)
        if not ok:
            self.status_label.config(text=f"Status: {notes[0]}", fg="#DC2626")
            return
        self.pdf_items = [(p, tk.BooleanVar(value=False)) for p in discovered_pdfs]
        self.generated_map, self.errors_map, self.folder_notes = {}, {}, notes
        has_items = len(self.pdf_items) > 0
        self.select_all_btn.config(state="normal" if has_items else "disabled")
        self.extract_btn.config(state="normal" if has_items else "disabled")
        self.status_label.config(text=f"Status: Found {len(discovered_pdfs)} PDF(s) in '{self.target_dir.name}/' tree. Select files and click 'Extract PDF'.", fg="#2563EB" if discovered_pdfs else "#D97706")
        self.table.render(self.target_dir, self.pdf_items, self.generated_map, self.errors_map, self.folder_notes)

    def select_all_pdfs(self):
        """Checks every discovered PDF checkbox in the table."""
        if not self.pdf_items:
            return
        for _, var in self.pdf_items:
            var.set(True)
        self.status_label.config(text=f"Status: Selected all {len(self.pdf_items)} PDF(s). Click 'Extract PDF' to extract.", fg="#2563EB")

    def extract_checked_pdfs(self):
        if not self._ensure_target_folder():
            return
        selected_paths = [path for path, var in self.pdf_items if var.get()]
        if not selected_paths:
            self.status_label.config(text="Status: Please check at least one PDF before clicking 'Extract PDF'.", fg="#DC2626")
            return
        self.status_label.config(text=f"Status: Extracting {len(selected_paths)} selected PDF(s), please wait...", fg="#D97706")
        self.update()
        ok, gen_map, err_map = extract_selected_pdfs(selected_paths)
        self.generated_map.update(gen_map)
        self.errors_map.update(err_map)
        self.status_label.config(text=f"Status: Extracted {len(gen_map)} PDF(s) to their respective folders!" if ok else "Status: Extraction finished with errors.", fg="#059669" if ok else "#DC2626")
        self.table.render(self.target_dir, self.pdf_items, self.generated_map, self.errors_map, self.folder_notes)

    def clear_screen(self):
        default_content = Path("content")
        self.target_dir = default_content.resolve() if default_content.exists() and default_content.is_dir() else None
        self.pdf_items, self.generated_map, self.errors_map, self.folder_notes = [], {}, {}, []
        self._build_ui()
