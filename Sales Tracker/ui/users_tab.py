from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTableWidget, QTableWidgetItem,
    QDialog, QLabel, QLineEdit, QComboBox, QMessageBox, QHeaderView
)
from db import functions


class UsersTab(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()
        self.setLayout(layout)

        btn_layout = QHBoxLayout()
        self.btn_add = QPushButton("Добавить пользователя")
        self.btn_role = QPushButton("Изменить роль")
        self.btn_delete = QPushButton("Удалить")

        self.btn_add.clicked.connect(self.add_user)
        self.btn_role.clicked.connect(self.change_role)
        self.btn_delete.clicked.connect(self.delete_user)

        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_role)
        btn_layout.addWidget(self.btn_delete)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["ID", "Логин", "Роль"])
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.table)

        self.load_users()

    def load_users(self):
        """Загружает пользователей из БД в таблицу"""
        users = functions.get_all_users()
        self.table.setRowCount(len(users))

        for row, user in enumerate(users):
            self.table.setItem(row, 0, QTableWidgetItem(str(user[0])))
            self.table.setItem(row, 1, QTableWidgetItem(str(user[1])))
            self.table.setItem(row, 2, QTableWidgetItem(str(user[3])))

    def add_user(self):
        dialog = UserDialog()
        if dialog.exec_():
            username = dialog.input_username.text()
            password = dialog.input_password.text()
            role = dialog.combo_role.currentText()

            if not username or not password:
                QMessageBox.warning(self, "Ошибка", "Заполните все поля!")
                return

            functions.add_user(username, password, role)
            self.load_users()
            QMessageBox.information(self, "Успех", "Пользователь добавлен!")

    def change_role(self):
        selected = self.table.currentRow()
        if selected == -1:
            QMessageBox.warning(self, "Ошибка", "Выберите пользователя!")
            return

        user_id = int(self.table.item(selected, 0).text())
        username = self.table.item(selected, 1).text()
        current_role = self.table.item(selected, 2).text()

        if username == "admin":
            QMessageBox.warning(self, "Ошибка", "Нельзя изменить роль главного admin!")
            return

        # меняем роль на противоположную
        new_role = "user" if current_role == "admin" else "admin"

        reply = QMessageBox.question(
            self, "Подтверждение",
            f"Изменить роль {username} с '{current_role}' на '{new_role}'?",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            functions.update_user_role(user_id, new_role)
            self.load_users()
            QMessageBox.information(self, "Успех", f"Роль изменена на {new_role}!")

    def delete_user(self):
        selected = self.table.currentRow()
        if selected == -1:
            QMessageBox.warning(self, "Ошибка", "Выберите пользователя!")
            return

        user_id = int(self.table.item(selected, 0).text())
        username = self.table.item(selected, 1).text()

        if username == "admin":
            QMessageBox.warning(self, "Ошибка", "Нельзя удалить admin!")
            return

        try:
            functions.delete_user(user_id)
        except Exception:
            QMessageBox.warning(self, "Ошибка", "Нельзя удалить пользователя, у которого есть продажи!")
            return

        self.load_users()
        QMessageBox.information(self, "Успех", "Пользователь удалён!")


class UserDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Новый пользователь")
        self.setFixedSize(300, 200)

        layout = QVBoxLayout()
        self.setLayout(layout)

        layout.addWidget(QLabel("Логин:"))
        self.input_username = QLineEdit()
        layout.addWidget(self.input_username)

        layout.addWidget(QLabel("Пароль:"))
        self.input_password = QLineEdit()
        self.input_password.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.input_password)

        layout.addWidget(QLabel("Роль:"))
        self.combo_role = QComboBox()
        self.combo_role.addItem("user")
        self.combo_role.addItem("admin")
        layout.addWidget(self.combo_role)

        self.btn_save = QPushButton("Сохранить")
        self.btn_save.clicked.connect(self.accept)
        layout.addWidget(self.btn_save)