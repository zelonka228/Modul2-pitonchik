from __future__ import annotations

import json
from typing import List, Optional, Tuple

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QListWidget,
    QListWidgetItem,
    QFileDialog,
    QComboBox,
    QTextEdit,
    QGroupBox,
    QMessageBox,
)

from services.password_generator import PasswordGenerator
from storage.json_storage import JsonStorage
from models.account import Account


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Менеджер паролей")
        self.resize(860, 560)

        self.storage = JsonStorage()
        self.current_index: Optional[int] = None
        self.password_visible: bool = False

        self.init_ui()
        self.refresh_list()

    # ---------------- UI ----------------
    def init_ui(self) -> None:
        root = QVBoxLayout()

        # Поиск + фильтр
        top = QHBoxLayout()

        top.addWidget(QLabel("Поиск:"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Введите текст для поиска…")
        self.search_input.textChanged.connect(self.refresh_list)
        top.addWidget(self.search_input, 2)

        top.addWidget(QLabel("Сервис:"))
        self.service_filter = QComboBox()
        self.service_filter.currentTextChanged.connect(self.refresh_list)
        top.addWidget(self.service_filter, 1)

        root.addLayout(top)

        # Список
        self.list = QListWidget()
        self.list.itemClicked.connect(self.load_account)
        root.addWidget(self.list, 2)

        # Форма
        form_box = QGroupBox("Запись")
        form = QGridLayout()

        self.service_input = QLineEdit()
        self.login_input = QLineEdit()

        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)

        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https://…")

        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText("Описание / заметки")
        self.description_input.setFixedHeight(90)

        self.show_btn = QPushButton("Показать")
        self.show_btn.clicked.connect(self.toggle_password)

        self.gen_btn = QPushButton("Сгенерировать")
        self.gen_btn.clicked.connect(self.generate_password)

        # row 0
        form.addWidget(QLabel("Сервис"), 0, 0)
        form.addWidget(self.service_input, 0, 1, 1, 3)

        # row 1
        form.addWidget(QLabel("Логин"), 1, 0)
        form.addWidget(self.login_input, 1, 1, 1, 3)

        # row 2
        form.addWidget(QLabel("Пароль"), 2, 0)
        form.addWidget(self.password_input, 2, 1)
        form.addWidget(self.show_btn, 2, 2)
        form.addWidget(self.gen_btn, 2, 3)

        # row 3
        form.addWidget(QLabel("URL"), 3, 0)
        form.addWidget(self.url_input, 3, 1, 1, 3)

        # row 4
        form.addWidget(QLabel("Описание"), 4, 0, Qt.AlignmentFlag.AlignTop)
        form.addWidget(self.description_input, 4, 1, 1, 3)

        form_box.setLayout(form)
        root.addWidget(form_box, 1)

        # Кнопки действий
        actions = QHBoxLayout()

        self.add_btn = QPushButton("Добавить")
        self.save_btn = QPushButton("Сохранить")
        self.del_btn = QPushButton("Удалить")
        self.clear_btn = QPushButton("Очистить")

        self.add_btn.clicked.connect(self.add_account)
        self.save_btn.clicked.connect(self.save_account)
        self.del_btn.clicked.connect(self.delete_account)
        self.clear_btn.clicked.connect(self.clear_form)

        actions.addWidget(self.add_btn)
        actions.addWidget(self.save_btn)
        actions.addWidget(self.del_btn)
        actions.addStretch(1)
        actions.addWidget(self.clear_btn)

        root.addLayout(actions)

        # Импорт / экспорт
        io_layout = QHBoxLayout()
        self.imp_btn = QPushButton("Импорт JSON")
        self.exp_btn = QPushButton("Экспорт JSON")
        self.imp_btn.clicked.connect(self.import_data)
        self.exp_btn.clicked.connect(self.export_data)

        io_layout.addWidget(self.imp_btn)
        io_layout.addWidget(self.exp_btn)
        io_layout.addStretch(1)

        root.addLayout(io_layout)

        self.setLayout(root)
        self.setStyleSheet(self.style())

    def style(self) -> str:
        return """
        QWidget { background:#1e1e1e; color:#e0e0e0; }
        QLineEdit, QListWidget, QTextEdit, QComboBox {
            background:#2b2b2b;
            border:1px solid #444;
            padding:6px;
        }
        QComboBox::drop-down { border:0px; }
        QPushButton { background:#3a3a3a; padding:8px; border:1px solid #444; }
        QPushButton:hover { background:#505050; }
        QPushButton:disabled { background:#2f2f2f; color:#888; }
        QGroupBox { border:1px solid #444; margin-top:12px; }
        QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 4px; }
        """

    # --------------- helpers ---------------
    def _make_account_from_form(self) -> Account:
        return Account(
            service=self.service_input.text().strip(),
            login=self.login_input.text().strip(),
            password=self.password_input.text(),
            url=self.url_input.text().strip(),
            description=self.description_input.toPlainText().strip(),
        )

    def _matches_search(self, acc: Account, query: str) -> bool:
        if not query:
            return True
        q = query.lower()
        hay = "\n".join(
            [
                acc.service,
                acc.login,
                acc.password,
                acc.url,
                acc.description,
            ]
        ).lower()
        return q in hay

    def _filtered_accounts(self) -> List[Tuple[int, Account]]:
        all_acc = self.storage.all()
        selected_service = self.service_filter.currentText().strip()
        query = self.search_input.text().strip()

        out: List[Tuple[int, Account]] = []
        for idx, acc in enumerate(all_acc):
            if selected_service and selected_service != "Все" and acc.service != selected_service:
                continue
            if not self._matches_search(acc, query):
                continue
            out.append((idx, acc))
        return out

    def update_service_filter_options(self) -> None:
        current = self.service_filter.currentText() or "Все"
        services = sorted({a.service for a in self.storage.all() if a.service.strip()})

        self.service_filter.blockSignals(True)
        self.service_filter.clear()
        self.service_filter.addItem("Все")
        for s in services:
            self.service_filter.addItem(s)

        # восстановить выбранный фильтр, если он ещё есть
        if current in ["Все"] + services:
            self.service_filter.setCurrentText(current)
        else:
            self.service_filter.setCurrentText("Все")

        self.service_filter.blockSignals(False)

    # --------------- actions ---------------
    def refresh_list(self) -> None:
        self.update_service_filter_options()

        self.list.clear()
        for idx, acc in self._filtered_accounts():
            text = f"{acc.service} — {acc.login}" if acc.login else acc.service
            if acc.url:
                text += f"  ({acc.url})"
            item = QListWidgetItem(text)
            item.setData(Qt.ItemDataRole.UserRole, idx)
            self.list.addItem(item)

        # если текущая запись больше не существует — сброс
        if self.current_index is not None and self.current_index >= len(self.storage.all()):
            self.current_index = None

    def load_account(self, item: QListWidgetItem) -> None:
        idx = item.data(Qt.ItemDataRole.UserRole)
        if idx is None:
            return
        try:
            acc = self.storage.all()[int(idx)]
        except (ValueError, IndexError):
            return

        self.current_index = int(idx)
        self.service_input.setText(acc.service)
        self.login_input.setText(acc.login)
        self.password_input.setText(acc.password)
        self.url_input.setText(acc.url)
        self.description_input.setPlainText(acc.description)

        # по умолчанию скрываем пароль
        if not self.password_visible:
            self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
            self.show_btn.setText("Показать")

    def toggle_password(self) -> None:
        self.password_visible = not self.password_visible
        self.password_input.setEchoMode(
            QLineEdit.EchoMode.Normal if self.password_visible else QLineEdit.EchoMode.Password
        )
        self.show_btn.setText("Скрыть" if self.password_visible else "Показать")

    def generate_password(self) -> None:
        self.password_input.setText(PasswordGenerator.generate())

    def clear_form(self) -> None:
        self.current_index = None
        self.service_input.clear()
        self.login_input.clear()
        self.password_input.clear()
        self.url_input.clear()
        self.description_input.clear()

    def add_account(self) -> None:
        acc = self._make_account_from_form()

        if not acc.service:
            QMessageBox.warning(self, "Не заполнено", "Поле «Сервис» обязательно.")
            return

        self.storage.add(acc)
        self.refresh_list()
        self.clear_form()

    def save_account(self) -> None:
        if self.current_index is None:
            QMessageBox.information(self, "Нет выбора", "Выберите запись в списке, чтобы сохранить изменения.")
            return

        acc = self._make_account_from_form()
        if not acc.service:
            QMessageBox.warning(self, "Не заполнено", "Поле «Сервис» обязательно.")
            return

        self.storage.update(self.current_index, acc)
        self.refresh_list()

    def delete_account(self) -> None:
        if self.current_index is None:
            QMessageBox.information(self, "Нет выбора", "Выберите запись в списке, чтобы удалить её.")
            return

        res = QMessageBox.question(
            self,
            "Подтверждение",
            "Удалить выбранную запись?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if res != QMessageBox.StandardButton.Yes:
            return

        self.storage.delete(self.current_index)
        self.clear_form()
        self.refresh_list()

    def import_data(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Импорт JSON", "", "JSON (*.json)")
        if not path:
            return

        try:
            with open(path, "r", encoding="utf-8") as f:
                raw = json.load(f)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось прочитать файл.\n\n{e}")
            return

        if not isinstance(raw, list):
            QMessageBox.warning(self, "Неверный формат", "Ожидался JSON-массив (список записей).")
            return

        accounts = [Account.from_dict(x) for x in raw if isinstance(x, dict)]
        self.storage.set_all(accounts)
        self.clear_form()
        self.refresh_list()

    def export_data(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, "Экспорт JSON", "passwords.json", "JSON (*.json)")
        if not path:
            return
        if not path.lower().endswith(".json"):
            path += ".json"

        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump([a.to_dict() for a in self.storage.all()], f, indent=2, ensure_ascii=False)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить файл.\n\n{e}")
            return

        QMessageBox.information(self, "Готово", "Экспорт завершён.")
