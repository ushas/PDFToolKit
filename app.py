import argparse
import sys
import tkinter as tk
from tkinter import messagebox
from pathlib import Path
from src.ui_project1 import Project1Frame
from src.ui_project2 import Project2Frame
from src.ui_project7 import Project7Frame
from src.db_handler import fetch_questions_by_chapter
from src.extractor import extract_pdf_to_output

class PDFToolkitApp:
    """Main application window managing navigation tabs and the shared file viewer."""

    def __init__(self, root: tk.Tk, cli_pdf: str = "", cli_page: str = ""):
        self.root = root
        self.root.title("PDFToolKit — Single, Batch, DB & RSS Extractor")
        self.root.geometry("900x680")
        self.root.resizable(False, False)
        self.root.configure(bg="#F8FAFC")

        self.active_tab = "project1"

        self.main_shell = tk.Frame(self.root, bg="#F8FAFC")
        self.viewer_frame = tk.Frame(self.root, bg="#FFFFFF")

        self._build_shell()
        self.p1_frame = Project1Frame(
            self.workspace,
            self.open_file_viewer,
            default_pdf=cli_pdf,
            default_page=cli_page
        )
        self.p2_frame = Project2Frame(self.workspace, self.open_file_viewer)
        self.p7_frame = Project7Frame(self.workspace, self.open_file_viewer)
        self._show_active_tab()

    def _build_shell(self):
        self.main_shell.pack(fill="both", expand=True)

        nav = tk.Frame(self.main_shell, bg="#0F172A", height=56, padx=28)
        nav.pack(fill="x")
        nav.pack_propagate(False)

        tk.Label(nav, text="PDFToolKit", font=("Segoe UI", 15, "bold"), bg="#0F172A", fg="#FFFFFF").pack(side="left")

        self.p7_btn = tk.Button(
            nav, text="Project 7: RSS Multi-Thread", font=("Segoe UI", 10, "bold"),
            bg="#1E293B", fg="#FFFFFF", relief="flat", padx=14, pady=6, cursor="hand2",
            command=lambda: self._switch_tab("project7")
        )
        self.p7_btn.pack(side="right", padx=(10, 0), pady=10)

        self.p2_btn = tk.Button(
            nav, text="Project 2: Folder Tree Batch", font=("Segoe UI", 10, "bold"),
            bg="#1E293B", fg="#FFFFFF", relief="flat", padx=14, pady=6, cursor="hand2",
            command=lambda: self._switch_tab("project2")
        )
        self.p2_btn.pack(side="right", padx=(10, 0), pady=10)

        self.p1_btn = tk.Button(
            nav, text="Project 1: Single PDF & DB", font=("Segoe UI", 10, "bold"),
            bg="#2563EB", fg="#FFFFFF", relief="flat", padx=14, pady=6, cursor="hand2",
            command=lambda: self._switch_tab("project1")
        )
        self.p1_btn.pack(side="right", pady=10)

        self.workspace = tk.Frame(self.main_shell, bg="#F8FAFC")
        self.workspace.pack(fill="both", expand=True)

    def _switch_tab(self, tab: str):
        self.active_tab = tab
        self._show_active_tab()

    def _show_active_tab(self):
        self.p1_btn.config(bg="#2563EB" if self.active_tab == "project1" else "#1E293B")
        self.p2_btn.config(bg="#2563EB" if self.active_tab == "project2" else "#1E293B")
        self.p7_btn.config(bg="#2563EB" if self.active_tab == "project7" else "#1E293B")

        self.p1_frame.pack_forget()
        self.p2_frame.pack_forget()
        self.p7_frame.pack_forget()

        if self.active_tab == "project1":
            self.p1_frame.pack(fill="both", expand=True)
        elif self.active_tab == "project2":
            self.p2_frame.pack(fill="both", expand=True)
        else:
            self.p7_frame.pack(fill="both", expand=True)

    def open_file_viewer(self, file_path: Path | None):
        if not file_path or not file_path.exists():
            messagebox.showerror("File Not Found", "Output text file is not available.")
            return

        content = file_path.read_text(encoding="utf-8")
        self.main_shell.pack_forget()

        for w in self.viewer_frame.winfo_children():
            w.destroy()
        self.viewer_frame.pack(fill="both", expand=True)

        top_bar = tk.Frame(self.viewer_frame, bg="#0F172A", height=56, padx=24)
        top_bar.pack(fill="x")
        top_bar.pack_propagate(False)

        tk.Label(top_bar, text=f"Viewing: {file_path.parent.name}/{file_path.name}", font=("Segoe UI", 12, "bold"), bg="#0F172A", fg="#FFFFFF").pack(side="left", pady=12)
        tk.Button(top_bar, text="✕ Close File", font=("Segoe UI", 10, "bold"), bg="#EF4444", fg="#FFFFFF", relief="flat", padx=16, pady=5, cursor="hand2", command=self.close_file_viewer).pack(side="right", pady=12)

        text_frame = tk.Frame(self.viewer_frame, bg="#FFFFFF", padx=20, pady=20)
        text_frame.pack(fill="both", expand=True)

        scrollbar = tk.Scrollbar(text_frame)
        scrollbar.pack(side="right", fill="y")

        text_box = tk.Text(text_frame, wrap="word", font=("Consolas", 11), bg="#FFFFFF", fg="#1E293B", relief="flat", yscrollcommand=scrollbar.set)
        text_box.insert("1.0", content)
        text_box.config(state="disabled")
        text_box.pack(fill="both", expand=True)
        scrollbar.config(command=text_box.yview)

    def close_file_viewer(self):
        self.viewer_frame.pack_forget()
        self.main_shell.pack(fill="both", expand=True)

def print_chapter_questions_to_console(chapter_input: str):
    """Project 6: Queries MySQL for all questions in 'chapter_input' and prints them to the console."""
    ok, message, questions = fetch_questions_by_chapter(chapter_input, config_path="config.json")
    if not ok:
        print(f"\n{message}\n")
        return

    print(f"\n{'=' * 65}")
    print(f" {message}")
    print(f"{'=' * 65}")

    for idx, q in enumerate(questions, start=1):
        q_type = q.get("question_type", "OBJECTIVE")
        print(f"\nQ{idx}. [{q['subject_name']} - {q['chapter_name']} | {q_type}]")
        print(f"    Question : {q['question_text']}")
        if q.get("answer_options"):
            print(f"    Options  : {q['answer_options']}")
        if q.get("correct_answer"):
            print(f"    Answer   : {q['correct_answer']}")

    print(f"\n{'=' * 65}\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="PDFToolKit — Extract text or query questions from MySQL")
    parser.add_argument("-f", "--file", default="", help="PDF filename in /content or full path to PDF")
    parser.add_argument("-p", "--page", default="", help="Specific 1-based page number to extract")
    parser.add_argument("-c", "--chapter", nargs="?", const="", default=None, help="Chapter name to load and print questions from MySQL")
    args = parser.parse_args()

    # Project 6 CLI: Query and print chapter questions on console
    if args.chapter is not None:
        print_chapter_questions_to_console(args.chapter)
        sys.exit(0)

    # Project 3 CLI: Extract specific PDF / page on console without launching GUI
    if args.file:
        target_page = None
        if args.page.strip():
            if not args.page.strip().isdigit() or int(args.page.strip()) < 1:
                print(f"\nError: Invalid page number '{args.page}'. Please enter a positive integer.\n")
                sys.exit(1)
            target_page = int(args.page.strip())

        ok, message, out_path = extract_pdf_to_output(
            args.file.strip(),
            folder_path="content",
            page_number=target_page,
            use_regex=False
        )
        print(f"\n{message}")
        if ok and out_path:
            print(f"Saved to: {out_path}\n")
        sys.exit(0)

    # Default: Launch Desktop GUI
    root = tk.Tk()
    app = PDFToolkitApp(root, cli_pdf=args.file, cli_page=args.page)
    root.mainloop()
