@echo off
cd /d "%~dp0"

:menu
cls
echo ==================================================
echo            PDFToolKit - Standalone Launcher
echo ==================================================
echo  1. Launch Desktop UI (Projects 1 - 5)
echo  2. Query Questions by Chapter from MySQL (Project 6)
echo  3. Extract Specific Page via CLI (Project 3)
echo  4. Exit
echo ==================================================
set choice=
set /p choice="Select an option (1-4): "

if "%choice%"=="1" goto opt1
if "%choice%"=="2" goto opt2
if "%choice%"=="3" goto opt3
if "%choice%"=="4" exit
goto menu

:opt1
start "" ".venv\Scripts\pythonw.exe" app.py
goto menu

:opt2
set chap=
set /p chap="Enter Chapter Name (e.g. Chapter 1): "
set chap=%chap:"=%
".venv\Scripts\python.exe" app.py --chapter "%chap%"
pause
goto menu

:opt3
set fname=
set pnum=
set /p fname="Enter PDF filename in content/ (e.g. Chemistry Questions.pdf): "
set /p pnum="Enter Page Number: "
set fname=%fname:"=%
set pnum=%pnum:"=%
start "" ".venv\Scripts\pythonw.exe" app.py --file "%fname%" --page "%pnum%"
goto menu
