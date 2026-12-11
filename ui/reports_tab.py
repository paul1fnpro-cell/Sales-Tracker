from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel
)
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from utils.export import export_csv, export_json
from db import functions

class ReportsTab(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()
        self.setLayout(layout)

        btn_layout = QHBoxLayout()
        self.btn_revenue = QPushButton("Выручка по товарам")
        self.btn_top = QPushButton("Топ продаж")
        self.btn_csv = QPushButton("Экспорт CSV")
        self.btn_json = QPushButton("Экспорт JSON")

        self.btn_revenue.clicked.connect(self.show_revenue)
        self.btn_top.clicked.connect(self.show_top)
        self.btn_csv.clicked.connect(lambda: export_csv(self))
        self.btn_json.clicked.connect(lambda: export_json(self))

        btn_layout.addWidget(self.btn_revenue)
        btn_layout.addWidget(self.btn_top)
        btn_layout.addWidget(self.btn_csv)
        btn_layout.addWidget(self.btn_json)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        self.label_revenue = QLabel("Общая выручка: 0 тг")
        layout.addWidget(self.label_revenue)

        self.figure = Figure()
        self.canvas = FigureCanvas(self.figure)
        layout.addWidget(self.canvas)

        self.load_revenue()
        self.show_revenue()

    def load_revenue(self):
        revenue = functions.get_total_revenue()
        if revenue:
            self.label_revenue.setText(f"Общая выручка: {revenue} тг")
        else:
            self.label_revenue.setText("Общая выручка: 0 тг")

    def show_revenue(self):
        self.load_revenue()
        sales = functions.get_all_sales()

        self.figure.clear()
        ax = self.figure.add_subplot(111)

        if not sales:
            ax.text(0.5, 0.5, "Нет данных для отображения",
                    ha="center", va="center", fontsize=14)
            self.canvas.draw()
            return

        products = {}
        for sale in sales:
            name = sale[2]
            total = float(sale[4])
            if name in products:
                products[name] += total
            else:
                products[name] = total

        names = list(products.keys())
        values = list(products.values())

        ax.bar(names, values, color="steelblue")
        ax.set_title("Выручка по товарам")
        ax.set_xlabel("Товар")
        ax.set_ylabel("Сумма (тг)")
        self.canvas.draw()

    def show_top(self):
        self.load_revenue()
        top = functions.get_top_products()

        self.figure.clear()
        ax = self.figure.add_subplot(111)

        if not top:
            ax.text(0.5, 0.5, "Нет данных для отображения",
                    ha="center", va="center", fontsize=14)
            self.canvas.draw()
            return

        names = [row[0] for row in top]
        counts = [row[1] for row in top]

        ax.barh(names, counts, color="coral")
        ax.set_title("Топ товаров по количеству продаж")
        ax.set_xlabel("Количество")
        self.canvas.draw()