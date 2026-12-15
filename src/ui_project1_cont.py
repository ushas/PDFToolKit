import tkinter as tk

class Project1Card(tk.Frame):
    """Card layout for Project 1, 3 & 4: File picker, Subject/Chapter/Page inputs, Config Regex, & Buttons."""

    def __init__(self, parent, controller):
        super().__init__(parent, bg="#FFFFFF", bd=1, relief="solid", highlightbackground="#E2E8F0", highlightthickness=1)
        self.controller = controller
        self.place(relx=0.5, rely=0.5, anchor="center", width=800, height=580)

        tk.Label(self, text="PDF Question Extractor & MySQL Loader", font=("Segoe UI", 19, "bold"), bg="#FFFFFF", fg="#0F172A").pack(pady=(18, 2))
        tk.Label(self, text="Extract questions via config.json regex, save to .txt, or store structured records in MySQL", font=("Segoe UI", 10), bg="#FFFFFF", fg="#64748B").pack(pady=(0, 14))

        # File Selection Bar
        upload_frame = tk.Frame(self, bg="#F1F5F9", padx=18, pady=10)
        upload_frame.pack(fill="x", padx=36)

        self.file_label = tk.Label(upload_frame, text="No PDF file selected", font=("Segoe UI", 11), bg="#F1F5F9", fg="#334155", anchor="w", width=46)
        self.file_label.pack(side="left", padx=(0, 10))

        tk.Button(upload_frame, text="Browse / Upload PDF", font=("Segoe UI", 10, "bold"), bg="#2563EB", fg="#FFFFFF", relief="flat", padx=16, pady=6, cursor="hand2", command=controller.upload_pdf).pack(side="right")

        # Subject, Chapter & Page Row
        meta_frame = tk.Frame(self, bg="#F8FAFC", padx=18, pady=10, highlightbackground="#E2E8F0", highlightthickness=1)
        meta_frame.pack(fill="x", padx=36, pady=(10, 0))

        tk.Label(meta_frame, text="Subject:", font=("Segoe UI", 9, "bold"), bg="#F8FAFC", fg="#0F172A").pack(side="left")
        tk.Entry(meta_frame, textvariable=controller.subject_var, font=("Segoe UI", 10), width=18, relief="solid", bd=1).pack(side="left", padx=(6, 16))

        tk.Label(meta_frame, text="Chapter:", font=("Segoe UI", 9, "bold"), bg="#F8FAFC", fg="#0F172A").pack(side="left")
        tk.Entry(meta_frame, textvariable=controller.chapter_var, font=("Segoe UI", 10), width=20, relief="solid", bd=1).pack(side="left", padx=(6, 16))

        tk.Label(meta_frame, text="Page # (opt):", font=("Segoe UI", 9, "bold"), bg="#F8FAFC", fg="#0F172A").pack(side="left")
        tk.Entry(meta_frame, textvariable=controller.page_var, font=("Consolas", 10), width=6, justify="center", relief="solid", bd=1).pack(side="left", padx=(6, 0))

        # Config Regex Display Row
        cfg_frame = tk.Frame(self, bg="#F8FAFC", padx=18, pady=9, highlightbackground="#E2E8F0", highlightthickness=1)
        cfg_frame.pack(fill="x", padx=36, pady=(10, 0))

        self.regex_label = tk.Label(cfg_frame, text="", font=("Consolas", 10, "bold"), bg="#F8FAFC", fg="#0F172A", width=56, anchor="w")
        self.regex_label.pack(side="left")

        tk.Button(cfg_frame, text="Edit Regex", font=("Segoe UI", 9, "bold"), bg="#475569", fg="#FFFFFF", relief="flat", padx=12, pady=4, cursor="hand2", command=controller.edit_config_regex).pack(side="right")

        # Action Buttons
        btn_row = tk.Frame(self, bg="#FFFFFF")
        btn_row.pack(pady=(16, 10))

        self.extract_all_btn = tk.Button(btn_row, text="Extract All to .txt", font=("Segoe UI", 10, "bold"), bg="#334155", fg="#FFFFFF", relief="flat", padx=14, pady=10, cursor="hand2", state="disabled", command=controller.run_full_extraction)
        self.extract_all_btn.pack(side="left", padx=(0, 8))

        self.extract_btn = tk.Button(btn_row, text="Extract Regex to .txt", font=("Segoe UI", 10, "bold"), bg="#0F172A", fg="#FFFFFF", relief="flat", padx=14, pady=10, cursor="hand2", state="disabled", command=controller.run_extraction)
        self.extract_btn.pack(side="left", padx=(0, 8))

        self.db_btn = tk.Button(btn_row, text="Extract & Save to MySQL", font=("Segoe UI", 10, "bold"), bg="#059669", fg="#FFFFFF", relief="flat", padx=18, pady=10, cursor="hand2", state="disabled", command=controller.run_mysql_save)
        self.db_btn.pack(side="left", padx=(0, 10))

        self.clear_btn = tk.Button(btn_row, text="Clear Screen", font=("Segoe UI", 10, "bold"), bg="#E2E8F0", fg="#334155", relief="flat", padx=16, pady=10, cursor="hand2", state="disabled", command=controller.clear_screen)
        self.clear_btn.pack(side="left")

        # Status Label
        self.status_label = tk.Label(self, text="Status: Waiting for PDF selection...", font=("Segoe UI", 10, "bold"), bg="#FFFFFF", fg="#64748B", width=80)
        self.status_label.pack(pady=(0, 10))

        # Result Bar
        self.result_frame = tk.Frame(self, bg="#ECFDF5", padx=18, pady=10, highlightbackground="#A7F3D0", highlightthickness=1)
        self.output_name_label = tk.Label(self.result_frame, text="", font=("Segoe UI", 11, "bold"), bg="#ECFDF5", fg="#065F46")
        self.output_name_label.pack(side="left")

        tk.Button(self.result_frame, text="Open File", font=("Segoe UI", 10, "bold"), bg="#059669", fg="#FFFFFF", relief="flat", padx=16, pady=5, cursor="hand2", command=lambda: controller.open_viewer(controller.output_file_path)).pack(side="right")
