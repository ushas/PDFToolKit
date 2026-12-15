import tkinter as tk
from pathlib import Path

class ResultsTableFrame(tk.Frame):
    """Scrollable two-column table displaying PDF checkboxes and generated output files."""

    def __init__(self, parent, open_viewer_callback):
        super().__init__(parent, bg="#F8FAFC", bd=1, relief="solid", highlightbackground="#CBD5E1", highlightthickness=1)
        self.open_viewer = open_viewer_callback

        self.canvas = tk.Canvas(self, bg="#F8FAFC", highlightthickness=0)
        scrollbar = tk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.rows_frame = tk.Frame(self.canvas, bg="#F8FAFC", padx=10, pady=8)

        self.rows_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.rows_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def render(self, target_dir: Path | None, pdf_items: list, generated_map: dict, errors_map: dict, folder_notes: list):
        for w in self.rows_frame.winfo_children():
            w.destroy()

        for path, var in pdf_items:
            row = tk.Frame(self.rows_frame, bg="#FFFFFF", pady=5, padx=6, highlightbackground="#E2E8F0", highlightthickness=1)
            row.pack(fill="x", pady=3)

            if target_dir and (path.parent == target_dir or target_dir in path.parents):
                rel_label = f"{target_dir.name}/{path.relative_to(target_dir).as_posix()}"
            else:
                rel_label = f"{path.parent.name}/{path.name}"

            tk.Checkbutton(
                row, text=rel_label, variable=var, font=("Consolas", 10),
                bg="#FFFFFF", fg="#0F172A", activebackground="#FFFFFF",
                selectcolor="#FFFFFF", width=40, anchor="w", cursor="hand2"
            ).pack(side="left")

            right_col = tk.Frame(row, bg="#FFFFFF")
            right_col.pack(side="left", fill="x", expand=True, padx=(10, 0))

            if path in generated_map:
                out_path = generated_map[path]
                tk.Label(right_col, text=f"📄 {out_path.name}", font=("Consolas", 10, "bold"), bg="#FFFFFF", fg="#059669", anchor="w").pack(side="left")
                tk.Button(right_col, text="Open", font=("Segoe UI", 9, "bold"), bg="#059669", fg="#FFFFFF", relief="flat", padx=12, pady=2, cursor="hand2", command=lambda p=out_path: self.open_viewer(p)).pack(side="right", padx=(8, 4))
            elif path in errors_map:
                tk.Label(right_col, text=f"❌ {errors_map[path]}", font=("Segoe UI", 9, "bold"), bg="#FFFFFF", fg="#DC2626", anchor="w").pack(side="left")
            else:
                tk.Label(right_col, text="—", font=("Segoe UI", 10), bg="#FFFFFF", fg="#94A3B8", anchor="w").pack(side="left")

        for note in folder_notes:
            tk.Label(self.rows_frame, text=f"ℹ️ {note}", font=("Segoe UI", 9), bg="#F8FAFC", fg="#64748B", anchor="w").pack(fill="x", anchor="w", pady=(6, 0))
