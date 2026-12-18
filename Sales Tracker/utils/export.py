import csv
import json
from db import functions
from PyQt5.QtWidgets import QFileDialog, QMessageBox, QWidget

def export_csv(parent):
    sales = functions.get_all_sales()

    if not sales:
        QMessageBox.warning(parent, "Ошибка", "Нет данных для экспорта!")
        return

    path, _ = QFileDialog.getSaveFileName(parent, "Сохранить CSV", "sales.csv", "CSV Files (*.csv)")

    if path:
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "Продавец", "Товар", "Количество", "Сумма", "Дата"])
            writer.writerows(sales)
        QMessageBox.information(parent, "Успех", f"Файл сохранён!")

def export_json(parent):
    sales = functions.get_all_sales()

    if not sales:
        QMessageBox.warning(parent, "Ошибка", "Нет данных для экспорта!")
        return

    path, _ = QFileDialog.getSaveFileName(parent, "Сохранить JSON", "sales.json", "JSON Files (*.json)")

    if path:
        data = []
        for sale in sales:
            data.append({
                "id": sale[0],
                "продавец": sale[1],
                "товар": sale[2],
                "количество": sale[3],
                "сумма": float(sale[4]),
                "дата": sale[5]
            })

        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

        QMessageBox.information(parent, "Успех", f"Файл сохранён!")