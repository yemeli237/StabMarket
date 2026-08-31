# auth/auth_controller.py
from PySide6.QtWidgets import QStackedWidget, QWidget, QVBoxLayout
from auth.login_widget import LoginWidget
from auth.RoleConfigWidget import RoleConfigWidget

class AuthContainer(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)

        self.stacked_widget = QStackedWidget(self)
        self.layout.addWidget(self.stacked_widget)

        self.login_page = LoginWidget()
        self.config_page = RoleConfigWidget()

        self.stacked_widget.addWidget(self.login_page)   # Index 0
        self.stacked_widget.addWidget(self.config_page)  # Index 1

        self.login_page.goto_config.connect(self.show_config_page)
        self.config_page.back_to_login.connect(self.show_login_page)

    def show_config_page(self):
        self.config_page.clear_error()
        self.stacked_widget.setCurrentWidget(self.config_page)

    def show_login_page(self):
        self.login_page.clear_error()
        self.stacked_widget.setCurrentWidget(self.login_page)