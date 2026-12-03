# Troubleshooting

## setup.bat says "Python was not found"
Install Python 3.12 from <https://www.python.org/downloads/> and tick **Add python.exe to PATH**. If typing `python` opens the Microsoft Store, you only have the Store shortcut: install from python.org, then open a **new** terminal.

## "Your Python is too old"
CareerLens AI needs Python 3.10 or newer (3.12 recommended). Install a newer version; you can keep the old one.

## Package installation fails
- Check your internet connection, then run `setup.bat` again (it resumes where it stopped).
- Very new Python versions (3.14+) may not have ready-made packages yet. Install **Python 3.12** and delete the `.venv` folder before running `setup.bat` again.
- Behind a school or company proxy: `.venv\Scripts\python -m pip install -r requirements.txt --proxy http://user:pass@host:port`.
- "Access is denied": do not extract the ZIP inside `Program Files`; use Documents or Desktop.

## The browser does not open
Open <http://localhost:8501> manually. Keep the `run.bat` window open.

## "Port 8501 is already in use"
Another copy is running. Close it, or start on another port: `run.bat 8502`.

## PowerShell: "running scripts is disabled"
Use **Command Prompt** or double-click the `.bat` files. In VS Code, switch the terminal profile to *Command Prompt*.

## "No readable text was found" when uploading a PDF
The PDF is probably a scan or a picture. Export a text PDF from Word or Google Docs, or use the **Paste text** tab. OCR is not included.

## "The PDF is password protected"
Remove the password (open in a PDF viewer, save without protection) and upload again.

## Fonts look different / no internet
The page uses the Manrope web font when online and falls back to Segoe UI offline. Everything else works offline.

## I want to start fresh
*Settings > Reset database* (asks for confirmation). Or close the app and delete `data/careerlens.db`.

## Where is my data?
In `data/careerlens.db` (SQLite) on your computer. Nothing is uploaded anywhere. The file is excluded from Git by `.gitignore`.

## Running the tests
```
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest tests
```
