from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QTabWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFileDialog, QMessageBox
)
from db import functions
from ui.products_tab import ProductsTab
from ui.sales_tab import SalesTab
from ui.users_tab import UsersTab
from ui.reports_tab import ReportsTab
from ui.audit_tab import AuditTab
from utils import session
from utils.backup import create_backup


class MainWindow(QMainWindow):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.setWindowTitle("Sales Tracker")
        self.setMinimumSize(900, 600)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        central_widget.setLayout(layout)

        # верхняя панель: приветствие и кнопки
        top_layout = QHBoxLayout()
        self.label = QLabel(f"Добро пожаловать, {self.user[1]}! Роль: {self.user[3]}")
        top_layout.addWidget(self.label)
        top_layout.addStretch()

        if self.user[3] == "admin":
            self.btn_backup = QPushButton("Резервная копия")
            self.btn_backup.clicked.connect(self.make_backup)
            top_layout.addWidget(self.btn_backup)

        self.btn_logout = QPushButton("Выйти")
        self.btn_logout.clicked.connect(self.logout)
        top_layout.addWidget(self.btn_logout)

        layout.addLayout(top_layout)

        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        if self.user[3] == "admin":
            self.load_admin_tabs()
        else:
            self.load_user_tabs()

    def load_admin_tabs(self):
        self.tabs.addTab(ProductsTab(), "Товары")
        self.tabs.addTab(SalesTab(self.user), "Продажи")
        self.tabs.addTab(ReportsTab(), "Отчёты")
        self.tabs.addTab(UsersTab(), "Пользователи")
        self.tabs.addTab(AuditTab(), "Журнал")

    def load_user_tabs(self):
        self.tabs.addTab(SalesTab(self.user), "Мои продажи")

    def make_backup(self):
        """Создаёт резервную копию БД в выбранной папке"""
        folder = QFileDialog.getExistingDirectory(self, "Куда сохранить резервную копию")
        if not folder:
            return

        try:
            path = create_backup(folder)
        except RuntimeError as error:
            QMessageBox.warning(self, "Ошибка", str(error))
            return

        functions.log_action("Резервная копия", path)
        QMessageBox.information(self, "Готово", f"Копия сохранена:\n{path}")

    def logout(self):
        """Закрывает главное окно и возвращает на экран входа"""
        from ui.login import LoginWindow
        session.clear()
        self.login_window = LoginWindow()
        self.login_window.show()
        self.close()