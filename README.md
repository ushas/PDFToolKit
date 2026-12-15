PDFToolKit

A modular Python desktop and command-line toolkit for extracting text from native and scanned PDFs, traversing nested folder trees, filtering content via regular expressions, storing structured question banks in MySQL using Object-Oriented design, and fetching web content concurrently from RSS feeds.

Features Across 8 Integrated Modules

1. Project 1 — Single PDF Extraction with OCR Fallback:
   • Extracts text from selectable PDFs using pypdf and automatically falls back to pymupdf (2x DPI rendering) + rapidocr-onnxruntime for scanned or image-based pages.
   • Includes a built-in, non-destructive text viewer inside the application window.
2. Project 2 — Recursive Folder Tree Batch Extraction:
   • Traverses directory trees (os.walk) starting from /content or any user-selected folder, lists discovered .pdf files in a scrollable two-column checklist, and extracts selected files into matching .txt files inside their respective folders.
3. Project 3 — Page-Specific Extraction (GUI & CLI):
   • Supports extracting a specific 1-based page number from both the desktop UI and the command line (--file and --page).
4. Project 4 — Config-Driven Regular Expression Extraction:
   • Reads regex patterns from config.json (with an in-app Edit Regex editor) to extract targeted content such as questions, emails, phone numbers, or URLs.
5. Project 5 — MySQL Question Bank Storage:
   • Parses extracted questions, options, and answers and persists them into MySQL (pdf_toolkit_db.extracted_questions) with comprehensive connection, database, and table error handling.
6. Project 6 — Command-Line Chapter Querying:
   • Queries MySQL by chapter name via --chapter (including "All chapters") and prints formatted questions, options, and answers directly to the console.
7. Project 7 — Multithreaded RSS XML Link Extractor:
   • Parses RSS 2.0 .xml feeds (xml.etree.ElementTree), fetches all <item>/<link> web pages in parallel using concurrent.futures.ThreadPoolExecutor, and writes cleaned article text to output.txt.
8. Project 8 — OOP Polymorphic Question Hierarchy:
   • Implements an abstract storage interface (QuestionStoreInterface) and class inheritance (BaseQuestion -> SubjectiveQuestion, ObjectiveQuestion -> TrueFalseQuestion, MultipleChoiceQuestion) to classify and store Subjective, True/False, and Multiple-Choice questions automatically.

Project Structure

Show Code
Download diagram SVG

Setup & Installation


1. Clone & Create Virtual Environment

bash
git clone https://github.com/<your-username>/PDFToolKit.git
cd PDFToolKit
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
Use code with caution.

2. Configure MySQL Database

Run the following SQL script in MySQL Workbench or the MySQL CLI:
sql
CREATE DATABASE IF NOT EXISTS pdf_toolkit_db;
USE pdf_toolkit_db;

CREATE TABLE IF NOT EXISTS extracted_questions (
id INT AUTO_INCREMENT PRIMARY KEY,
subject_name VARCHAR(150) NOT NULL,
chapter_name VARCHAR(150) NOT NULL,
question_type VARCHAR(30) NOT NULL DEFAULT 'MULTIPLE_CHOICE',
question_text TEXT NOT NULL,
answer_options TEXT,
correct_answer TEXT,
source_pdf VARCHAR(255),
created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
Use code with caution.

3. Create config.json

Copy config.example.json to config.json in the project root and update "password" with your local MySQL password:
json
{
"regex": "^(?:Q\\.?\\s*\\d+\\s*[-\\.:\\)]\\s*|\\d+[\\.\\)]\\s+).*|^[A-Da-d][\\)\\.]\\s+.*|^(?:True|False)$|^Answer:\\s*.+",
"db_regex": "^(?:Q\\.?\\s*\\d+\\s*[-\\.:\\)]\\s*|\\d+[\\.\\)]\\s+).*",
"options_regex": "^(?:[A-Da-d][\\)\\.]\\s+.*|True|False)$",
"answer_regex": "^Answer:\\s*(.+)",
"mysql": {
"host": "localhost",
"port": 3306,
"user": "root",
"password": "YOUR_MYSQL_PASSWORD",
"database": "pdf_toolkit_db",
"table": "extracted_questions"
}
}
Use code with caution.

Usage


Desktop GUI & Interactive Launcher

• Windows One-Click Menu: Double-click demo_launcher.bat to launch the GUI or run CLI commands interactively.
• Direct GUI Launch:bash
python app.py
Use code with caution.

Command-Line Interface (CLI)

• Extract a specific page from a PDF (Project 3):bash
python app.py --file "Chemistry Questions.pdf" --page 2
Use code with caution.
• Load and print all questions for a chapter from MySQL (Project 6):bash
python app.py --chapter "Chapter 1: Basic concepts of chemistry"
python app.py --chapter "All chapters"
Use code with caution.