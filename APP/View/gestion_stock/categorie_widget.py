from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit,
    QPushButton, QFrame, QScrollArea, QGridLayout
)

class CategorieWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.controller = None  # Référence au contrôleur
        self.setup_ui()
        self.apply_styles()

    def setup_ui(self):
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(15, 15, 15, 15)
        self.main_layout.setSpacing(15)

        # 1. Barre d'outils haut
        toolbar_frame = QFrame()
        toolbar_frame.setObjectName("toolbarFrame")
        toolbar_layout = QHBoxLayout(toolbar_frame)
        toolbar_layout.setContentsMargins(10, 8, 10, 8)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Rechercher une catégorie...")

        self.btn_add_category = QPushButton("+ Nouvelle Catégorie")
        self.btn_add_category.setObjectName("btnAdd")

        toolbar_layout.addWidget(self.search_input, stretch=1)
        toolbar_layout.addWidget(self.btn_add_category)

        self.main_layout.addWidget(toolbar_frame)

        # 2. Zone défilante adaptative pour les cartes (Grid Layout)
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)

        self.cards_container = QWidget()
        self.grid_layout = QGridLayout(self.cards_container)
        self.grid_layout.setSpacing(15)
        self.grid_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)

        self.scroll_area.setWidget(self.cards_container)
        self.main_layout.addWidget(self.scroll_area)

    def resizeEvent(self, event):
        """ Déclenché automatiquement lors du redimensionnement de la fenêtre """
        super().resizeEvent(event)
        if self.controller:
            self.controller.filter_categories()

    def apply_styles(self):
        self.setStyleSheet("""
            #toolbarFrame {
                background-color: #252525;
                border: 1px solid #333333;
                border-radius: 8px;
            }
            QLineEdit {
                background-color: #303030;
                color: #ffffff;
                border: 1px solid #414141;
                border-radius: 6px;
                padding: 6px 12px;
                min-height: 28px;
            }
            QLineEdit:focus { border: 1px solid #087fc9; }
            #btnAdd {
                background-color: #087fc9;
                color: #ffffff;
                font-weight: bold;
                border: none;
                border-radius: 6px;
                padding: 6px 14px;
                min-height: 28px;
            }
            #btnAdd:hover { background-color: #0b91df; }
        """)