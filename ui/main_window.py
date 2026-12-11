from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QTabWidget,
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton
)
from ui.products_tab import ProductsTab
from ui.sales_tab import SalesTab
from ui.users_tab import UsersTab
from ui.reports_tab import ReportsTab


class MainWindow(QMainWindow):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.setWindowTitle("Sales Tracker")
        self.setMinimumSize(800, 600)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        central_widget.setLayout(layout)

        top_layout = QHBoxLayout()
        self.label = QLabel(f"Добро пожаловать, {self.user[1]}! Роль: {self.user[3]}")
        self.btn_logout = QPushButton("Выйти")
        self.btn_logout.clicked.connect(self.logout)
        top_layout.addWidget(self.label)
        top_layout.addStretch()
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

    def load_user_tabs(self):
        self.tabs.addTab(SalesTab(self.user), "Мои продажи")

    def logout(self):
        """Закрывает главное окно и возвращает на экран входа"""
        from ui.login import LoginWindow
        self.login_window = LoginWindow()
        self.login_window.show()
        self.close()