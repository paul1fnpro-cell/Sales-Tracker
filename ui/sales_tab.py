from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTableWidget, QTableWidgetItem,
    QDialog, QLabel, QComboBox, QLineEdit,
    QMessageBox, QHeaderView
)
from datetime import datetime, timedelta
from db import functions


def format_date(raw_date):
    """Переводит дату из формата базы (2026-12-03 14:30) в 03.12.2026 14:30"""
    try:
        return datetime.strptime(str(raw_date), "%Y-%m-%d %H:%M").strftime("%d.%m.%Y %H:%M")
    except ValueError:
        return str(raw_date)


class SalesTab(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user

        layout = QVBoxLayout()
        self.setLayout(layout)

        # кнопки
        btn_layout = QHBoxLayout()
        self.btn_add = QPushButton("Новая продажа")
        self.btn_delete = QPushButton("Удалить продажу")
        self.btn_add.clicked.connect(self.add_sale)
        self.btn_delete.clicked.connect(self.delete_sale)
        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_delete)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        # фильтры
        filter_layout = QHBoxLayout()

        filter_layout.addWidget(QLabel("Период:"))
        self.combo_date = QComboBox()
        self.combo_date.addItems(["Все", "Сегодня", "Неделя", "Месяц"])
        self.combo_date.currentIndexChanged.connect(self.apply_filters)
        filter_layout.addWidget(self.combo_date)

        # фильтр по продавцу только для admin
        if self.user[3] == "admin":
            filter_layout.addWidget(QLabel("Продавец:"))
            self.combo_user = QComboBox()
            self.combo_user.addItem("Все")
            for user_row in functions.get_all_users():
                self.combo_user.addItem(user_row[1])
            self.combo_user.currentIndexChanged.connect(self.apply_filters)
            filter_layout.addWidget(self.combo_user)

        filter_layout.addStretch()
        layout.addLayout(filter_layout)

        # таблица
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "ID", "Продавец", "Товар", "Количество", "Сумма", "Дата"
        ])
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)

        # ширина колонок: "Товар" растягивается, остальные по содержимому
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)

        layout.addWidget(self.table)

        self.all_sales = []
        self.load_sales()

    def load_sales(self):
        """Загружает продажи из БД: admin видит все, user только свои"""
        if self.user[3] == "admin":
            self.all_sales = functions.get_all_sales()
        else:
            self.all_sales = functions.get_user_sales(self.user[0])
        self.apply_filters()

    def apply_filters(self):
        """Применяет фильтры по дате и по продавцу"""
        filtered = self.all_sales
        now = datetime.now()
        date_filter = self.combo_date.currentText()

        # дата всегда последняя колонка в записи продажи
        if date_filter == "Сегодня":
            today = now.strftime("%Y-%m-%d")
            filtered = list(filter(lambda s: str(s[-1]).startswith(today), filtered))
        elif date_filter == "Неделя":
            week_ago = (now - timedelta(days=7)).strftime("%Y-%m-%d")
            filtered = list(filter(lambda s: str(s[-1]) >= week_ago, filtered))
        elif date_filter == "Месяц":
            month_ago = (now - timedelta(days=30)).strftime("%Y-%m-%d")
            filtered = list(filter(lambda s: str(s[-1]) >= month_ago, filtered))

        if self.user[3] == "admin":
            user_filter = self.combo_user.currentText()
            if user_filter != "Все":
                filtered = list(filter(lambda s: s[1] == user_filter, filtered))

        self.show_sales(filtered)

    def show_sales(self, sales):
        """Выводит список продаж в таблицу, дату показывает в формате дд.мм.гггг чч:мм"""
        self.table.setRowCount(len(sales))
        for row, sale in enumerate(sales):
            for col, value in enumerate(sale):
                if col == len(sale) - 1:
                    value = format_date(value)
                self.table.setItem(row, col, QTableWidgetItem(str(value)))

    def add_sale(self):
        products = functions.get_all_products()
        if not products:
            QMessageBox.warning(self, "Ошибка", "Нет товаров!")
            return

        dialog = SaleDialog(products)
        if dialog.exec_():
            product_id = dialog.get_product_id()
            quantity = dialog.input_quantity.text()

            if not quantity:
                QMessageBox.warning(self, "Ошибка", "Введите количество!")
                return

            try:
                quantity = int(quantity)
            except ValueError:
                QMessageBox.warning(self, "Ошибка", "Количество должно быть числом!")
                return

            if quantity <= 0:
                QMessageBox.warning(self, "Ошибка", "Количество должно быть больше 0!")
                return

            product = products[dialog.combo_product.currentIndex()]

            if quantity > product[3]:
                QMessageBox.warning(self, "Ошибка", f"Недостаточно товара! Остаток: {product[3]}")
                return

            sale_date = datetime.now().strftime("%Y-%m-%d %H:%M")
            functions.add_sale(product_id, self.user[0], quantity, sale_date)
            self.load_sales()
            QMessageBox.information(self, "Успех", "Продажа записана!")

    def delete_sale(self):
        selected = self.table.currentRow()
        if selected == -1:
            QMessageBox.warning(self, "Ошибка", "Выберите продажу!")
            return

        sale_id = int(self.table.item(selected, 0).text())
        seller = self.table.item(selected, 1).text()

        if self.user[3] != "admin" and seller != self.user[1]:
            QMessageBox.warning(self, "Ошибка", "Можно удалять только свои продажи!")
            return

        functions.delete_sale(sale_id)
        self.load_sales()
        QMessageBox.information(self, "Успех", "Продажа удалена!")


class SaleDialog(QDialog):
    def __init__(self, products):
        super().__init__()
        self.products = products
        self.setWindowTitle("Новая продажа")
        self.setFixedSize(300, 180)

        layout = QVBoxLayout()
        self.setLayout(layout)

        layout.addWidget(QLabel("Товар:"))
        self.combo_product = QComboBox()
        for product in products:
            self.combo_product.addItem(f"{product[1]} (остаток: {product[3]})")
        layout.addWidget(self.combo_product)

        layout.addWidget(QLabel("Количество:"))
        self.input_quantity = QLineEdit()
        layout.addWidget(self.input_quantity)

        self.btn_save = QPushButton("Сохранить")
        self.btn_save.clicked.connect(self.accept)
        layout.addWidget(self.btn_save)

    def get_product_id(self):
        index = self.combo_product.currentIndex()
        return self.products[index][0]