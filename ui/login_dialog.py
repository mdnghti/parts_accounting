from typing import Optional
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTextBrowser,
    QVBoxLayout,
)

from models.user import User
from services.auth_service import authenticate_user


HELP_HTML = """
<h2>Призначення системи</h2>
<p>
Програма є курсовою роботою та призначена для автоматизації обліку
автозапчастин легкових автомобілів у магазині або автосервісі: ведення
складу, оформлення приходу й розходу товарів, робота з довідниками та
формування звітів.
</p>

<h2>Основні можливості</h2>
<ul>
    <li><b>Склад та запчастини</b> — перегляд залишків, пошук і фільтрація
        за категорією чи маркою авто, підсвічування дефіциту, додавання
        та редагування позицій.</li>
    <li><b>Прихід і розхід</b> — оформлення прибуткових та видаткових
        накладних з автоматичною зміною залишків і контролем їх
        достатності.</li>
    <li><b>Довідники</b> — категорії запчастин, марки й моделі автомобілів
        (з фотографіями), постачальники та клієнти.</li>
    <li><b>Звіти</b> — залишки на складі, рух товарів за період та обороти
        по контрагентах з експортом у Excel (.xlsx) і PDF (.pdf).</li>
    <li><b>Розмежування прав</b> — адміністратор має повний доступ,
        а комірник працює зі складом і документами без права видалення
        довідників.</li>
</ul>

<h2>Облікові записи для демонстрації</h2>
<ul>
    <li><b>Адміністратор:</b> логін <code>admin</code>, пароль
        <code>admin123</code></li>
    <li><b>Комірник:</b> логін <code>keeper</code>, пароль
        <code>keeper123</code></li>
</ul>
"""


class HelpDialog(QDialog):
    """Довідка про призначення та можливості програми."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Довідка")
        self.resize(560, 480)

        layout = QVBoxLayout(self)

        browser = QTextBrowser()
        browser.setHtml(HELP_HTML)
        browser.setOpenExternalLinks(True)
        layout.addWidget(browser)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        close_btn = QPushButton("Закрити")
        close_btn.setDefault(True)
        close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(close_btn)
        layout.addLayout(btn_layout)


class LoginDialog(QDialog):
    """Діалогове вікно авторизації користувача."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Вхід до системи обліку")
        self.setFixedSize(460, 430)
        self.user: Optional[User] = None

        self._init_ui()

    def _init_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        # Заголовок курсової роботи
        coursework_label = QLabel("Курсова робота")
        coursework_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        font = coursework_label.font()
        font.setPointSize(12)
        font.setBold(True)
        coursework_label.setFont(font)
        layout.addWidget(coursework_label)

        topic_label = QLabel(
            "Автоматизована система обліку запчастин легкових автомобілів"
        )
        topic_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        topic_label.setWordWrap(True)
        font = topic_label.font()
        font.setPointSize(14)
        font.setBold(True)
        topic_label.setFont(font)
        layout.addWidget(topic_label)

        divider = QFrame()
        divider.setFrameShape(QFrame.Shape.HLine)
        divider.setFrameShadow(QFrame.Shadow.Sunken)
        layout.addWidget(divider)

        # Підзаголовок форми
        title_label = QLabel("Авторизація в системі")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        font = title_label.font()
        font.setPointSize(11)
        font.setBold(True)
        title_label.setFont(font)
        layout.addWidget(title_label)

        # Форма введення
        form_layout = QFormLayout()
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Введіть логін (напр. admin або keeper)")
        self.username_input.setText("admin")  # Зручно для курсової

        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setPlaceholderText("Введіть пароль")
        self.password_input.setText("admin123")  # За замовчуванням для демонстрації

        form_layout.addRow("Логін:", self.username_input)
        form_layout.addRow("Пароль:", self.password_input)
        layout.addLayout(form_layout)

        # Кнопки
        btn_layout = QHBoxLayout()
        self.login_btn = QPushButton("Увійти")
        self.login_btn.setDefault(True)
        self.login_btn.clicked.connect(self._handle_login)

        self.help_btn = QPushButton("Довідка")
        self.help_btn.clicked.connect(self._show_help)

        self.cancel_btn = QPushButton("Вийти")
        self.cancel_btn.clicked.connect(self.reject)

        btn_layout.addWidget(self.login_btn)
        btn_layout.addWidget(self.help_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addLayout(btn_layout)

    def _show_help(self) -> None:
        HelpDialog(self).exec()

    def _handle_login(self) -> None:
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()

        if not username or not password:
            QMessageBox.warning(self, "Помилка", "Будь ласка, заповніть логін та пароль.")
            return

        user = authenticate_user(username, password)
        if not user:
            QMessageBox.critical(
                self,
                "Помилка входу",
                "Невірний логін або пароль. Перевірте введені дані.",
            )
            return

        self.user = user
        self.accept()
