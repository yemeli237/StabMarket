import sys
from PySide6.QtWidgets import QApplication, QWidget


class Launcher(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()

    def initUI(self):
        self.setWindowTitle('Launcher')
        self.setGeometry(100, 100, 300, 200)
        self.show()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    launcher = Launcher()
    sys.exit(app.exec())