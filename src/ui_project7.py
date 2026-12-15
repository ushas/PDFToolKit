import tkinter as tk
from tkinter import filedialog
from pathlib import Path
from src.rss_extractor import parse_rss_links, extract_rss_links_parallel

class Project7Frame(tk.Frame):
    """UI screen for Project 7: Multithreaded RSS XML Link Content Extractor."""

    def __init__(self, parent, open_viewer_callback):
        super().__init__(parent, bg="#F8FAFC")
        self.open_viewer = open_viewer_callback
        self.xml_path: Path | None = None
        self.output_path: Path | None = None
        self._build_ui()

    def _build_ui(self):
        for w in self.winfo_children():
            w.destroy()

        card = tk.Frame(self, bg="#FFFFFF", bd=1, relief="solid", highlightbackground="#E2E8F0", highlightthickness=1)
        card.place(relx=0.5, rely=0.5, anchor="center", width=820, height=560)

        tk.Label(card, text="Multithreaded RSS Link Extractor", font=("Segoe UI", 20, "bold"), bg="#FFFFFF", fg="#0F172A").pack(pady=(20, 2))
        tk.Label(card, text="Load an RSS .xml file, fetch all <item> links in parallel threads, and write to output.txt", font=("Segoe UI", 10), bg="#FFFFFF", fg="#64748B").pack(pady=(0, 14))

        # File Selection Bar
        top_bar = tk.Frame(card, bg="#F1F5F9", padx=18, pady=11)
        top_bar.pack(fill="x", padx=36)

        self.file_label = tk.Label(top_bar, text="No RSS XML file selected", font=("Segoe UI", 10, "bold"), bg="#F1F5F9", fg="#334155", anchor="w", width=50)
        self.file_label.pack(side="left")

        tk.Button(top_bar, text="Browse RSS XML", font=("Segoe UI", 9, "bold"), bg="#2563EB", fg="#FFFFFF", relief="flat", padx=16, pady=6, cursor="hand2", command=self.browse_xml).pack(side="right")

        # Action Buttons
        btn_row = tk.Frame(card, bg="#FFFFFF")
        btn_row.pack(pady=(14, 10))

        self.run_btn = tk.Button(btn_row, text="Extract Links (Multi-Thread)", font=("Segoe UI", 10, "bold"), bg="#0F172A", fg="#FFFFFF", relief="flat", padx=20, pady=9, cursor="hand2", state="disabled", command=self.run_rss_extraction)
        self.run_btn.pack(side="left", padx=(0, 10))

        self.open_btn = tk.Button(btn_row, text="Open output.txt", font=("Segoe UI", 10, "bold"), bg="#059669", fg="#FFFFFF", relief="flat", padx=18, pady=9, cursor="hand2", state="disabled", command=lambda: self.open_viewer(self.output_path))
        self.open_btn.pack(side="left", padx=(0, 10))

        tk.Button(btn_row, text="Clear Screen", font=("Segoe UI", 10, "bold"), bg="#E2E8F0", fg="#334155", relief="flat", padx=16, pady=9, cursor="hand2", command=self.clear_screen).pack(side="left")

        # Status Label
        self.status_label = tk.Label(card, text="Status: Select an RSS .xml file to begin.", font=("Segoe UI", 10, "bold"), bg="#FFFFFF", fg="#64748B", width=82)
        self.status_label.pack(pady=(2, 10))

        # Discovered Links & Thread Execution Log Box
        log_box = tk.Frame(card, bg="#F8FAFC", bd=1, relief="solid", highlightbackground="#CBD5E1", highlightthickness=1)
        log_box.pack(fill="both", expand=True, padx=36, pady=(0, 22))

        self.log_text = tk.Text(log_box, wrap="word", font=("Consolas", 10), bg="#F8FAFC", fg="#1E293B", relief="flat", padx=12, pady=10, state="disabled")
        self.log_text.pack(fill="both", expand=True)

    def _write_log(self, lines: list[str]):
        self.log_text.config(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.insert("1.0", "\n".join(lines))
        self.log_text.config(state="disabled")

    def browse_xml(self):
        content_dir = Path("content")
        start_dir = str(content_dir.resolve()) if content_dir.exists() else "."
        chosen = filedialog.askopenfilename(initialdir=start_dir, title="Select RSS XML File", filetypes=[("XML Files", "*.xml"), ("All Files", "*.*")])
        if not chosen:
            return

        self.xml_path = Path(chosen).resolve()
        self.output_path = None
        self.open_btn.config(state="disabled")
        self.file_label.config(text=self.xml_path.name)

        ok, msg, items = parse_rss_links(str(self.xml_path))
        if ok:
            self.run_btn.config(state="normal")
            self.status_label.config(text=f"Status: {msg} Click 'Extract Links (Multi-Thread)'.", fg="#2563EB")
            preview = [f"Discovered {len(items)} link(s) in '{self.xml_path.name}':\n"] + [f"  {i}. {it['title']} -> {it['link']}" for i, it in enumerate(items, start=1)]
            self._write_log(preview)
        else:
            self.run_btn.config(state="disabled")
            self.status_label.config(text=f"Status: {msg}", fg="#DC2626")
            self._write_log([msg])

    def run_rss_extraction(self):
        if not self.xml_path:
            return

        self.status_label.config(text="Status: Fetching RSS links in parallel threads, please wait...", fg="#D97706")
        self.update()

        target_output = str(self.xml_path.parent / "output.txt")
        ok, msg, out_path, logs = extract_rss_links_parallel(str(self.xml_path), output_file_path=target_output)

        if ok and out_path:
            self.output_path = out_path
            self.open_btn.config(state="normal")
            self.status_label.config(text=f"Status: {msg}", fg="#059669")
            self._write_log([f"Success: {msg}\n"] + logs)
        else:
            self.status_label.config(text=f"Status: {msg}", fg="#DC2626")
            self._write_log([msg])

    def clear_screen(self):
        self.xml_path = None
        self.output_path = None
        self._build_ui()
