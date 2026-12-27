"""System clipboard helper."""

from PySide6.QtWidgets import QApplication


def copy_text(text: str) -> None:
    if not text.strip():
        raise ValueError("There is no reply to copy.")

    app = QApplication.instance()

    if app is None:
        raise RuntimeError(
            "The desktop application is not running."
        )

    app.clipboard().setText(text)