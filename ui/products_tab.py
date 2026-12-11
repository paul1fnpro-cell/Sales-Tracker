from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTableWidget, QTableWidgetItem,
    QDialog, QLabel, QLineEdit, QMessageBox, QHeaderView
)
from db import functions


class ProductsTab(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()
        self.setLayout(layout)

        # поиск
        search_layout = QHBoxLayout()
        self.input_search = QLineEdit()
        self.input_search.setPlaceholderText("Поиск товара...")
        self.input_search.textChanged.connect(self.search_products)
        search_layout.addWidget(self.input_search)
        layout.addLayout(search_layout)

        # кнопки
        btn_layout = QHBoxLayout()
        self.btn_add = QPushButton("Добавить товар")
        self.btn_edit = QPushButton("Редактировать")
        self.btn_delete = QPushButton("Удалить")

        self.btn_add.clicked.connect(self.add_product)
        self.btn_edit.clicked.connect(self.edit_product)
        self.btn_delete.clicked.connect(self.delete_product)

        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_edit)
        btn_layout.addWidget(self.btn_delete)
        layout.addLayout(btn_layout)

        # таблица: "Название" растягивается, остальные по содержимому
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "Название", "Цена", "Остаток"])
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)

        layout.addWidget(self.table)

        self.all_products = []
        self.load_products()

    def load_products(self):
        self.all_products = functions.get_all_products()
        self.show_products(self.all_products)

    def show_products(self, products):
        self.table.setRowCount(len(products))
        for row, product in enumerate(products):
            self.table.setItem(row, 0, QTableWidgetItem(str(product[0])))
            self.table.setItem(row, 1, QTableWidgetItem(str(product[1])))
            self.table.setItem(row, 2, QTableWidgetItem(str(product[2])))
            self.table.setItem(row, 3, QTableWidgetItem(str(product[3])))

    def search_products(self):
        text = self.input_search.text().lower()
        filtered = list(filter(lambda p: text in str(p[1]).lower(), self.all_products))
        self.show_products(filtered)

    def add_product(self):
        dialog = ProductDialog()
        if dialog.exec_():
            name = dialog.input_name.text()
            price = dialog.input_price.text()
            stock = dialog.input_stock.text()

            if not name or not price or not stock:
                QMessageBox.warning(self, "Ошибка", "Заполните все поля!")
                return

            try:
                price = float(price)
                stock = int(stock)
            except ValueError:
                QMessageBox.warning(self, "Ошибка", "Цена и остаток должны быть числами!")
                return

            functions.add_product(name, price, stock)
            self.load_products()

    def edit_product(self):
        selected = self.table.currentRow()
        if selected == -1:
            QMessageBox.warning(self, "Ошибка", "Выберите товар!")
            return

        product_id = int(self.table.item(selected, 0).text())
        name = self.table.item(selected, 1).text()
        price = self.table.item(selected, 2).text()
        stock = self.table.item(selected, 3).text()

        dialog = ProductDialog(name, price, stock)
        if dialog.exec_():
            new_name = dialog.input_name.text()
            new_price = dialog.input_price.text()
            new_stock = dialog.input_stock.text()

            if not new_name or not new_price or not new_stock:
                QMessageBox.warning(self, "Ошибка", "Заполните все поля!")
                return

            try:
                new_price = float(new_price)
                new_stock = int(new_stock)
            except ValueError:
                QMessageBox.warning(self, "Ошибка", "Цена и остаток должны быть числами!")
                return

            functions.update_product(product_id, new_name, new_price, new_stock)
            self.load_products()

    def delete_product(self):
        selected = self.table.currentRow()
        if selected == -1:
            QMessageBox.warning(self, "Ошибка", "Выберите товар!")
            return

        product_id = int(self.table.item(selected, 0).text())

        try:
            functions.delete_product(product_id)
            self.load_products()
            QMessageBox.information(self, "Успех", "Товар удалён!")
        except Exception:
            QMessageBox.warning(self, "Ошибка", "Нельзя удалить товар у которого есть продажи!")


class ProductDialog(QDialog):
    def __init__(self, name="", price="", stock=""):
        super().__init__()
        self.setWindowTitle("Товар")
        self.setFixedSize(300, 200)

        layout = QVBoxLayout()
        self.setLayout(layout)

        layout.addWidget(QLabel("Название:"))
        self.input_name = QLineEdit(name)
        layout.addWidget(self.input_name)

        layout.addWidget(QLabel("Цена:"))
        self.input_price = QLineEdit(price)
        layout.addWidget(self.input_price)

        layout.addWidget(QLabel("Остаток:"))
        self.input_stock = QLineEdit(stock)
        layout.addWidget(self.input_stock)

        self.btn_save = QPushButton("Сохранить")
        self.btn_save.clicked.connect(self.accept)
        layout.addWidget(self.btn_save)