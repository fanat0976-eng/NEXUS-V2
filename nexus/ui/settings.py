"""Settings window — PyQt6 configuration dialog."""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QLineEdit, QPushButton, QGroupBox
)
from PyQt6.QtCore import Qt
from nexus.ui.theme import STYLESHEET, COLORS
from nexus.daemon.i18n import t, set_lang, get_lang, get_langs


class SettingsWindow(QDialog):
    def __init__(self, config, parent=None):
        super().__init__(parent)
        self.config = config
        self.setWindowTitle(t("settings"))
        self.setFixedSize(320, 280)
        self.setStyleSheet(STYLESHEET)
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)

        # Language
        group_lang = QGroupBox(t("language"))
        lang_layout = QHBoxLayout()
        self.lang_combo = QComboBox()
        langs = get_langs()
        self.lang_combo.addItems(langs.values())
        self._lang_map = {v: k for k, v in langs.items()}
        current = langs.get(get_lang(), "Русский")
        self.lang_combo.setCurrentText(current)
        self.lang_combo.currentTextChanged.connect(self._on_lang_change)
        lang_layout.addWidget(self.lang_combo)
        group_lang.setLayout(lang_layout)
        layout.addWidget(group_lang)

        # Model info
        group_model = QGroupBox("Model")
        model_layout = QHBoxLayout()
        self.model_label = QLabel(self.config.get("llm.model_path", "auto"))
        model_layout.addWidget(self.model_label)
        group_model.setLayout(model_layout)
        layout.addWidget(group_model)

        # Buttons
        btn_layout = QHBoxLayout()
        save_btn = QPushButton(t("save"))
        save_btn.clicked.connect(self._save)
        btn_layout.addWidget(save_btn)

        cancel_btn = QPushButton(t("cancel"))
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

    def _on_lang_change(self, text):
        lang_code = self._lang_map.get(text, "ru")
        set_lang(lang_code)
        self.config.set("nexus.language", lang_code)
        # Update all labels
        self.setWindowTitle(t("settings"))

    def _save(self):
        self.config.set("nexus.language", get_lang())
        self.accept()
