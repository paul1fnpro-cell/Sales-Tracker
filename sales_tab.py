from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTableWidget, QTableWidgetItem,
    QDialog, QLabel, QComboBox, QLineEdit,
    QMessageBox
)
from datetime import datetime
import functions

class SalesTab(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user

        layout = QVBoxLayout()
        self.setLayout(layout)

        btn_layout = QHBoxLayout()
        self.btn_add = QPushButton("Новая продажа")
        self.btn_delete = QPushButton("Удалить продажу")

        self.btn_add.clicked.connect(self.add_sale)
        self.btn_delete.clicked.connect(self.delete_sale)

        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_delete)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "ID", "Продавец", "Товар", "Количество", "Сумма", "Дата"
        ])
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        layout.addWidget(self.table)

        self.load_sales()

    def load_sales(self):
        if self.user[3] == "admin":
            sales = functions.get_all_sales()
        else:
            sales = functions.get_user_sales(self.user[0])

        self.table.setRowCount(len(sales))

        for row, sale in enumerate(sales):
            for col, value in enumerate(sale):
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

        # user может удалять только свои продажи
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