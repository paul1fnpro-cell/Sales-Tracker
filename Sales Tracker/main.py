import sys
from PyQt5.QtWidgets import QApplication

from db import database
from ui.login import LoginWindow


def main():
    database.init_db()

    app = QApplication(sys.argv)

    window = LoginWindow()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()