
# Smart Email Reply Generator

A Windows desktop application that analyzes incoming emails using predefined Python rules and generates three reusable reply suggestions. Built with Python, PySide6, and SQLite, it works offline without an AI API.

## Features

- Manual email input
- Automatic email category detection with manual override
- Automatic priority and incoming-tone detection
- Professional, Friendly, Formal, and Concise reply tones
- Three reply suggestions
- Editable replies with Undo, Redo, Clear, and Copy
- Word and character counting
- Basic reply quality checker
- Custom template management
- SQLite reply history
- Light Professional desktop interface

## Requirements

- Windows 10 or 11
- Python 3.12
- PowerShell
- Visual Studio Code (recommended)

## Development Setup

Open PowerShell in the project folder.

Create a virtual environment:

    py -3.12 -m venv .venv

Activate the environment:

    .\.venv\Scripts\Activate.ps1

Install dependencies:

    python -m pip install -r requirements.txt

Launch:

    python main.py

## Database

The application automatically creates its SQLite database at:

    %LOCALAPPDATA%\SmartEmailReplyGenerator\email_history.db

The database stores custom templates and saved reply history.

## Run Unit Tests

    python -m unittest discover -s tests -v

## Build Executable

    python -m PyInstaller --noconfirm --clean --windowed --onedir --name SmartEmailReplyGenerator --paths . main.py

The executable is generated inside:

    dist\SmartEmailReplyGenerator\

Keep the entire distribution folder together.

## Windows Installer

Use Inno Setup 6 to create a Windows installer from the PyInstaller distribution folder.

The installer should include the executable and all required distribution files.

## Privacy

Email analysis and reply generation run locally. No AI API or Gmail connection is required.

Generated replies should be reviewed before sending.
