from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit,
    QPushButton, QVBoxLayout, QMessageBox
)
from db import database
from utils import session
from utils.logger import get_logger

logger = get_logger("login")


class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sales Tracker - Вход")
        self.setFixedSize(300, 200)

        self.label_user = QLabel("Логин:")
        self.input_user = QLineEdit()

        self.label_pass = QLabel("Пароль:")
        self.input_pass = QLineEdit()
        self.input_pass.setEchoMode(QLineEdit.Password)

        self.btn_login = QPushButton("Войти")
        self.btn_login.clicked.connect(self.check_login)

        layout = QVBoxLayout()
        layout.addWidget(self.label_user)
        layout.addWidget(self.input_user)
        layout.addWidget(self.label_pass)
        layout.addWidget(self.input_pass)
        layout.addWidget(self.btn_login)
        self.setLayout(layout)

    def check_login(self):
        """Проверяет логин и пароль в БД и открывает главное окно"""
        username = self.input_user.text()
        password = self.input_pass.text()

        user = database.get_user(username, password)

        if not user:
            logger.warning("неудачная попытка входа: %s", username)
            QMessageBox.warning(self, "Ошибка", "Неверный логин или пароль!")
            return

        session.set_username(user[1])
        logger.info("вход в систему: %s", username)

        from ui.main_window import MainWindow
        self.main_window = MainWindow(user)
        self.main_window.show()
        self.close()