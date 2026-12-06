from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTableWidget, QTableWidgetItem,
    QDialog, QLabel, QLineEdit, QComboBox, QMessageBox
)
import functions

class UsersTab(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()
        self.setLayout(layout)

        btn_layout = QHBoxLayout()
        self.btn_add = QPushButton("Добавить пользователя")
        self.btn_delete = QPushButton("Удалить")

        self.btn_add.clicked.connect(self.add_user)
        self.btn_delete.clicked.connect(self.delete_user)

        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_delete)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["ID", "Логин", "Роль"])
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        layout.addWidget(self.table)

        self.load_users()

    def load_users(self):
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

        functions.delete_user(user_id)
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