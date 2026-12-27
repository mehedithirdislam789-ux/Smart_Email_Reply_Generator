
"""Light Glass PySide6 desktop interface for Smart Email Reply Generator."""

import re

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QTextEdit,
    QComboBox,
    QListWidget,
    QLineEdit,
    QFormLayout,
    QStackedWidget,
    QMessageBox,
    QSplitter,
    QFrame,
)

from app.email_analyzer import analyze_email, CATEGORIES
from app.reply_generator import (
    TONE_MODULES,
    generate_replies,
    check_quality,
)
from app import database
from app.clipboard import copy_text


STYLE = """
QMainWindow {
    background: #eaf1fc;
}

QWidget {
    color: #172b4d;
    font-family: "Segoe UI";
    font-size: 13px;
}

QWidget#root {
    background: #eaf1fc;
}

QWidget#sidebar {
    background: rgba(255, 255, 255, 210);
    border: 1px solid #d7e5f6;
    border-radius: 20px;
}

QWidget#page {
    background: rgba(255, 255, 255, 175);
    border: 1px solid #d9e6f5;
    border-radius: 20px;
}

QWidget#section {
    background: rgba(255, 255, 255, 140);
    border: 1px solid #dbe7f6;
    border-radius: 16px;
}

QTextEdit, QLineEdit, QComboBox, QListWidget {
    background: rgba(255, 255, 255, 225);
    border: 1px solid #cddcf1;
    border-radius: 12px;
    padding: 9px;
    color: #172b4d;
    selection-background-color: #8bb8fa;
}

QTextEdit:focus, QLineEdit:focus,
QComboBox:focus, QListWidget:focus {
    border: 2px solid #76a8f5;
    background: #ffffff;
}

QListWidget::item {
    padding: 10px;
    margin: 3px;
    border-radius: 8px;
}

QListWidget::item:hover {
    background: #eaf3ff;
}

QListWidget::item:selected {
    background: #d5e8ff;
    color: #163b75;
}

QPushButton {
    background: rgba(255, 255, 255, 220);
    color: #24466e;
    border: 1px solid #c9d9ee;
    border-radius: 11px;
    padding: 9px 12px;
    font-weight: 600;
    min-height: 18px;
}

QPushButton:hover {
    background: #e5f0ff;
    border: 1px solid #94baf1;
}

QPushButton:pressed {
    background: #c9dffc;
}

QPushButton#primary {
    background: #3478ec;
    color: #ffffff;
    border: 1px solid #3478ec;
    font-weight: 700;
}

QPushButton#primary:hover {
    background: #2466d6;
}

QPushButton#navigation {
    text-align: left;
    padding: 12px 16px;
    background: transparent;
    border: 1px solid transparent;
}

QPushButton#navigation:hover {
    background: #e6f0ff;
}

QPushButton#navigation:checked {
    background: #dceaff;
    border: 1px solid #bcd5f9;
    color: #1557b6;
}

QLabel {
    background: transparent;
    color: #213657;
}

QLabel#heading {
    font-size: 22px;
    font-weight: 700;
    color: #16345d;
    padding: 5px 0;
}

QLabel#muted {
    color: #6c83a4;
}

QComboBox::drop-down {
    border: none;
    width: 25px;
}

QComboBox QAbstractItemView {
    background: #ffffff;
    color: #172b4d;
    selection-background-color: #d5e8ff;
}

QScrollBar:vertical {
    background: #edf3fc;
    width: 10px;
    border: none;
}

QScrollBar::handle:vertical {
    background: #b5ccec;
    border-radius: 5px;
    min-height: 24px;
}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar:horizontal {
    background: #edf3fc;
    height: 10px;
    border: none;
}

QScrollBar::handle:horizontal {
    background: #b5ccec;
    border-radius: 5px;
    min-width: 24px;
}

QScrollBar::add-line:horizontal,
QScrollBar::sub-line:horizontal {
    width: 0px;
}

QStatusBar {
    background: #e3edfa;
    color: #45658e;
    border-top: 1px solid #cfddf0;
}

QSplitter::handle {
    background: transparent;
}

QMessageBox {
    background: #f5f9ff;
}
"""


def button(label, handler, primary=False):
    item = QPushButton(label)

    if primary:
        item.setObjectName("primary")

    item.clicked.connect(handler)
    return item


def make_page():
    page = QWidget()
    page.setObjectName("page")

    layout = QVBoxLayout(page)
    layout.setContentsMargins(20, 20, 20, 20)
    layout.setSpacing(12)

    return page, layout


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Smart Email Reply Generator")
        self.resize(1250, 820)
        self.setMinimumSize(950, 650)
        self.setStyleSheet(STYLE)

        self.suggestions = []
        self.template_rows = []
        self.history_rows = []
        self.editing_template_id = None

        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)

        outer = QHBoxLayout(root)
        outer.setContentsMargins(16, 16, 16, 16)
        outer.setSpacing(16)

        side = QWidget()
        side.setObjectName("sidebar")
        side.setFixedWidth(220)

        sidebar = QVBoxLayout(side)
        sidebar.setContentsMargins(14, 20, 14, 20)
        sidebar.setSpacing(10)

        heading = QLabel("Smart Email Reply\nGenerator")
        heading.setObjectName("heading")
        sidebar.addWidget(heading)

        sidebar.addSpacing(20)

        self.pages = QStackedWidget()
        self.navigation_buttons = []

        page_titles = (
            "Email Generator",
            "Templates",
            "History",
            "Settings",
        )

        for index, title in enumerate(page_titles):
            nav_button = QPushButton(title)
            nav_button.setObjectName("navigation")
            nav_button.setCheckable(True)

            nav_button.clicked.connect(
                lambda _checked=False, i=index: self.show_page(i)
            )

            sidebar.addWidget(nav_button)
            self.navigation_buttons.append(nav_button)

        sidebar.addStretch()

        footer = QLabel("Offline • Local Processing")
        footer.setObjectName("muted")
        footer.setWordWrap(True)
        sidebar.addWidget(footer)

        outer.addWidget(side)
        outer.addWidget(self.pages, 1)

        self.pages.addWidget(self.build_generator())
        self.pages.addWidget(self.build_templates())
        self.pages.addWidget(self.build_history())
        self.pages.addWidget(self.build_settings())

        self.statusBar().showMessage(
            "Ready - All processing is local"
        )

        self.show_page(0)

    def error(self, exc):
        QMessageBox.warning(
            self,
            "Operation unsuccessful",
            str(exc),
        )

    def show_page(self, index):
        self.pages.setCurrentIndex(index)

        for i, nav_button in enumerate(self.navigation_buttons):
            nav_button.setChecked(i == index)

        if index == 1:
            self.refresh_templates()

        if index == 2:
            self.refresh_history()

    def build_generator(self):
        page, layout = make_page()

        title = QLabel("Email Generator")
        title.setObjectName("heading")
        layout.addWidget(title)

        splitter = QSplitter(Qt.Orientation.Horizontal)

        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(4, 4, 8, 4)
        left_layout.setSpacing(10)

        left_layout.addWidget(QLabel("Incoming email"))

        self.email_input = QTextEdit()
        self.email_input.setPlaceholderText(
            "Paste or type an incoming email here..."
        )
        left_layout.addWidget(self.email_input, 3)

        left_layout.addWidget(
            button("Analyze Email", self.analyze, True)
        )

        form = QFormLayout()
        form.setSpacing(10)

        self.category = QComboBox()
        self.category.addItems(CATEGORIES)

        self.tone = QComboBox()
        self.tone.addItems(TONE_MODULES.keys())

        self.priority = QLabel("Not analyzed")
        self.incoming_tone = QLabel("Not analyzed")

        form.addRow("Category (editable):", self.category)
        form.addRow("Reply tone:", self.tone)
        form.addRow("Priority:", self.priority)
        form.addRow("Incoming tone:", self.incoming_tone)

        left_layout.addLayout(form)

        left_layout.addWidget(
            button(
                "Generate / Regenerate 3 Replies",
                self.generate,
                True,
            )
        )

        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(8, 4, 4, 4)
        right_layout.setSpacing(10)

        right_layout.addWidget(QLabel("Reply suggestions"))

        self.suggestion_list = QListWidget()

        self.suggestion_list.currentRowChanged.connect(
            self.select_suggestion
        )

        right_layout.addWidget(self.suggestion_list, 1)

        right_layout.addWidget(
            QLabel("Editable final reply")
        )

        self.reply_editor = QTextEdit()
        self.reply_editor.setPlaceholderText(
            "Select a suggestion to edit..."
        )

        self.reply_editor.textChanged.connect(
            self.update_counter
        )

        right_layout.addWidget(self.reply_editor, 3)

        self.counter = QLabel("0 words - 0 characters")
        self.counter.setObjectName("muted")
        right_layout.addWidget(self.counter)

        tools = QHBoxLayout()
        tools.setSpacing(8)

        tool_actions = (
            ("Undo", self.reply_editor.undo),
            ("Redo", self.reply_editor.redo),
            ("Clear", self.reply_editor.clear),
            ("Copy", self.copy_reply),
        )

        for label, callback in tool_actions:
            tools.addWidget(button(label, callback))

        right_layout.addLayout(tools)

        right_layout.addWidget(
            button(
                "Check Reply Quality",
                self.quality_check,
            )
        )

        self.quality_result = QLabel(
            "Quality feedback will appear here."
        )
        self.quality_result.setWordWrap(True)
        self.quality_result.setObjectName("muted")

        right_layout.addWidget(self.quality_result)

        right_layout.addWidget(
            button(
                "Save Reply to History",
                self.save_reply,
                True,
            )
        )

        splitter.addWidget(left)
        splitter.addWidget(right)
        splitter.setSizes([480, 620])

        layout.addWidget(splitter, 1)

        return page

    def analyze(self):
        try:
            result = analyze_email(
                self.email_input.toPlainText()
            )

            self.category.setCurrentText(result.category)
            self.priority.setText(result.priority)
            self.incoming_tone.setText(result.incoming_tone)

            self.statusBar().showMessage(
                "Email analyzed. You can adjust the category."
            )

        except Exception as exc:
            self.error(exc)

    def generate(self):
        try:
            email = self.email_input.toPlainText()

            if not email.strip():
                raise ValueError(
                    "Enter an incoming email first."
                )

            category = self.category.currentText()
            tone = self.tone.currentText()

            custom = [
                row["content"]
                for row in database.get_templates(
                    category,
                    tone,
                )
            ]

            self.suggestions = generate_replies(
                category,
                tone,
                custom,
            )

            self.suggestion_list.clear()

            for index, reply in enumerate(
                self.suggestions,
                1,
            ):
                preview = " ".join(reply.split())[:95]

                self.suggestion_list.addItem(
                    f"Suggestion {index}: {preview}..."
                )

            self.suggestion_list.setCurrentRow(0)

            self.statusBar().showMessage(
                "Three suggestions generated locally."
            )

        except Exception as exc:
            self.error(exc)

    def select_suggestion(self, index):
        if not 0 <= index < len(self.suggestions):
            return

        current_text = self.reply_editor.toPlainText()

        if (
            current_text.strip()
            and self.reply_editor.document().isModified()
        ):
            answer = QMessageBox.question(
                self,
                "Replace edited reply?",
                "Selecting a suggestion replaces the "
                "current edited reply. Continue?",
            )

            if answer != QMessageBox.StandardButton.Yes:
                self.suggestion_list.blockSignals(True)
                self.suggestion_list.setCurrentRow(-1)
                self.suggestion_list.blockSignals(False)
                return

        self.reply_editor.setPlainText(
            self.suggestions[index]
        )

        self.reply_editor.document().setModified(False)

        self.quality_result.setText(
            "Quality feedback will appear here."
        )

    def update_counter(self):
        text = self.reply_editor.toPlainText()

        words = re.findall(
            r"\b[\w']+\b",
            text,
        )

        self.counter.setText(
            f"{len(words)} words - {len(text)} characters"
        )

    def copy_reply(self):
        try:
            copy_text(
                self.reply_editor.toPlainText()
            )

            self.statusBar().showMessage(
                "Reply copied to clipboard."
            )

        except Exception as exc:
            self.error(exc)

    def quality_check(self):
        feedback = check_quality(
            self.reply_editor.toPlainText()
        )

        self.quality_result.setText(
            " | ".join(feedback)
        )

    def save_reply(self):
        try:
            database.save_history(
                self.email_input.toPlainText(),
                self.category.currentText(),
                self.tone.currentText(),
                self.reply_editor.toPlainText(),
            )

            self.statusBar().showMessage(
                "Reply saved to local history."
            )

        except Exception as exc:
            self.error(exc)

    def build_templates(self):
        page, layout = make_page()

        title = QLabel("Custom Templates")
        title.setObjectName("heading")
        layout.addWidget(title)

        description = QLabel(
            "Built-in templates are protected. "
            "Custom templates can be edited or deleted."
        )
        description.setWordWrap(True)
        layout.addWidget(description)

        self.template_list = QListWidget()

        self.template_list.currentRowChanged.connect(
            self.load_template
        )

        layout.addWidget(self.template_list, 2)

        form = QFormLayout()
        form.setSpacing(10)

        self.template_name = QLineEdit()

        self.template_category = QComboBox()
        self.template_category.addItems(CATEGORIES)

        self.template_tone = QComboBox()
        self.template_tone.addItems(TONE_MODULES.keys())

        form.addRow("Template name:", self.template_name)
        form.addRow("Category:", self.template_category)
        form.addRow("Tone:", self.template_tone)

        layout.addLayout(form)

        self.template_content = QTextEdit()
        self.template_content.setPlaceholderText(
            "Write the full reusable reply text..."
        )

        layout.addWidget(self.template_content, 2)

        actions = QHBoxLayout()
        actions.setSpacing(8)

        actions.addWidget(
            button("New Template", self.new_template)
        )

        actions.addWidget(
            button("Save Template", self.save_template, True)
        )

        actions.addWidget(
            button("Delete Selected", self.delete_template)
        )

        layout.addLayout(actions)

        return page

    def refresh_templates(self):
        try:
            self.template_rows = database.get_templates()

            self.template_list.blockSignals(True)
            self.template_list.clear()

            for row in self.template_rows:
                self.template_list.addItem(
                    f"{row['name']} - "
                    f"{row['category']} - "
                    f"{row['tone']}"
                )

            self.template_list.blockSignals(False)

        except Exception as exc:
            self.template_list.blockSignals(False)
            self.error(exc)

    def load_template(self, index):
        if not 0 <= index < len(self.template_rows):
            return

        row = self.template_rows[index]

        self.editing_template_id = row["id"]
        self.template_name.setText(row["name"])
        self.template_category.setCurrentText(row["category"])
        self.template_tone.setCurrentText(row["tone"])
        self.template_content.setPlainText(row["content"])

    def new_template(self):
        self.editing_template_id = None

        self.template_list.blockSignals(True)
        self.template_list.clearSelection()
        self.template_list.setCurrentRow(-1)
        self.template_list.blockSignals(False)

        self.template_name.clear()
        self.template_content.clear()

        self.template_category.setCurrentIndex(0)
        self.template_tone.setCurrentIndex(0)

    def save_template(self):
        try:
            database.save_template(
                self.template_name.text(),
                self.template_category.currentText(),
                self.template_tone.currentText(),
                self.template_content.toPlainText(),
                self.editing_template_id,
            )

            self.new_template()
            self.refresh_templates()

            self.statusBar().showMessage(
                "Custom template saved."
            )

        except Exception as exc:
            self.error(exc)

    def delete_template(self):
        if self.editing_template_id is None:
            self.error(
                "Select a custom template to delete."
            )
            return

        answer = QMessageBox.question(
            self,
            "Delete Template",
            "Permanently delete this custom template?",
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            database.delete_template(
                self.editing_template_id
            )

            self.new_template()
            self.refresh_templates()

        except Exception as exc:
            self.error(exc)

    def build_history(self):
        page, layout = make_page()

        title = QLabel("Reply History")
        title.setObjectName("heading")
        layout.addWidget(title)

        self.history_list = QListWidget()

        self.history_list.currentRowChanged.connect(
            self.show_history
        )

        layout.addWidget(self.history_list, 2)

        self.history_detail = QTextEdit()
        self.history_detail.setReadOnly(True)

        layout.addWidget(self.history_detail, 2)

        actions = QHBoxLayout()
        actions.setSpacing(8)

        actions.addWidget(
            button(
                "Reopen in Generator",
                self.reopen_history,
            )
        )

        actions.addWidget(
            button(
                "Copy Reply",
                self.copy_history,
            )
        )

        actions.addWidget(
            button(
                "Delete Selected",
                self.remove_history,
            )
        )

        layout.addLayout(actions)

        return page

    def refresh_history(self):
        try:
            self.history_rows = database.get_history()

            self.history_list.blockSignals(True)
            self.history_list.clear()

            for row in self.history_rows:
                self.history_list.addItem(
                    f"{row['created_at']} - "
                    f"{row['category']} - "
                    f"{row['tone']}"
                )

            self.history_list.blockSignals(False)
            self.history_detail.clear()

        except Exception as exc:
            self.history_list.blockSignals(False)
            self.error(exc)

    def selected_history(self):
        index = self.history_list.currentRow()

        if not 0 <= index < len(self.history_rows):
            raise ValueError(
                "Select a history record first."
            )

        return self.history_rows[index]

    def show_history(self, index):
        if not 0 <= index < len(self.history_rows):
            return

        row = self.history_rows[index]

        self.history_detail.setPlainText(
            f"INCOMING EMAIL:\n"
            f"{row['incoming_email']}\n\n"
            f"SAVED REPLY:\n"
            f"{row['reply']}"
        )

    def reopen_history(self):
        try:
            row = self.selected_history()

            self.email_input.setPlainText(
                row["incoming_email"]
            )

            self.category.setCurrentText(
                row["category"]
            )

            self.tone.setCurrentText(
                row["tone"]
            )

            self.suggestions = []
            self.suggestion_list.clear()

            self.reply_editor.setPlainText(
                row["reply"]
            )

            self.priority.setText("Not analyzed")
            self.incoming_tone.setText("Not analyzed")

            self.show_page(0)

        except Exception as exc:
            self.error(exc)

    def copy_history(self):
        try:
            row = self.selected_history()

            copy_text(row["reply"])

            self.statusBar().showMessage(
                "Saved reply copied."
            )

        except Exception as exc:
            self.error(exc)

    def remove_history(self):
        try:
            row = self.selected_history()

            answer = QMessageBox.question(
                self,
                "Delete History",
                "Permanently delete this history record?",
            )

            if answer == QMessageBox.StandardButton.Yes:
                database.delete_history(row["id"])
                self.refresh_history()

        except Exception as exc:
            self.error(exc)

    def build_settings(self):
        page, layout = make_page()

        title = QLabel("Settings")
        title.setObjectName("heading")
        layout.addWidget(title)

        layout.addWidget(
            QLabel("Theme: Light Glass")
        )

        layout.addWidget(
            QLabel(
                "Processing: Offline rule-based Python"
            )
        )

        layout.addWidget(
            QLabel("Database location:")
        )

        path = QLabel(str(database.DB_PATH))
        path.setWordWrap(True)
        layout.addWidget(path)

        notice = QLabel(
            "Generated replies are suggestions. "
            "Review them before sending."
        )
        notice.setWordWrap(True)
        layout.addWidget(notice)

        layout.addStretch()

        return page
