from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QTabWidget,
    QVBoxLayout, QLabel
)
from products_tab import ProductsTab
from sales_tab import SalesTab
from users_tab import UsersTab
from reports_tab import ReportsTab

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

        self.label = QLabel(f"Добро пожаловать, {self.user[1]}! Роль: {self.user[3]}")
        layout.addWidget(self.label)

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