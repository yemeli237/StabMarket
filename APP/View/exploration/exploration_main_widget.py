
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
    QStackedWidget, QFrame, QLabel
)

from exploration.dashboard_widget import DashboardWidget
from exploration.users_widget import UsersWidget
from exploration.users_logique import UsersLogique
from exploration.historique_widget import HistoriqueWidget
from exploration.historique_logique import HistoriqueLogique

class ExplorationMainWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        self.apply_styles()

    def setup_ui(self):
        # Layout principal horizontal
        self.main_layout = QHBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        # 1. Zone de contenu empilée à droite
        self.sub_stacked_widget = QStackedWidget()
        
        self.page_dashboard = DashboardWidget()
        self.page_utilisateurs = self.page_users = UsersWidget()
        self.users_controller = UsersLogique(self.page_users)
        self.sub_stacked_widget.addWidget(self.page_users)

        self.page_historique = HistoriqueWidget()
        self.historique_controller = HistoriqueLogique(self.page_historique)

        self.page_rapports = self._create_placeholder_page(" Rapports & Exportation PDF/Excel")

        self.sub_stacked_widget.addWidget(self.page_dashboard)    # Index 0
        self.sub_stacked_widget.addWidget(self.page_utilisateurs) # Index 1
        self.sub_stacked_widget.addWidget(self.page_historique)   # Index 2
        self.sub_stacked_widget.addWidget(self.page_rapports)     # Index 3

        # 2. Sidebar verticale identique à Gestion des stocks
        self.setup_sidebar()

        # Assemblage
        self.main_layout.addWidget(self.sidebar_frame)
        self.main_layout.addWidget(self.sub_stacked_widget, stretch=1)

    def setup_sidebar(self):
        self.sidebar_frame = QFrame()
        self.sidebar_frame.setObjectName("subSidebarFrame")
        self.sidebar_frame.setFixedWidth(200)

        layout = QVBoxLayout(self.sidebar_frame)
        layout.setContentsMargins(12, 20, 12, 20)
        layout.setSpacing(10)

        # Titre de la section (Gras et blanc, comme "Gestion des stocks")
        lbl_title = QLabel("Exploration")
        lbl_title.setObjectName("sidebarHeader")
        layout.addWidget(lbl_title)

        layout.addSpacing(10)

        # Boutons du sous-menu
        self.btn_dashboard = QPushButton("Dashboard")
        self.btn_utilisateurs = QPushButton("Utilisateurs")
        self.btn_historique = QPushButton("Historique Ventes")
        self.btn_rapports = QPushButton("Rapports")

        self.nav_buttons = [
            (self.btn_dashboard, 0),
            (self.btn_utilisateurs, 1),
            (self.btn_historique, 2),
            (self.btn_rapports, 3),
        ]

        for btn, index in self.nav_buttons:
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _, idx=index: self.switch_sub_page(idx))
            layout.addWidget(btn)

        layout.addStretch()

        # Sélection par défaut : Dashboard
        self.switch_sub_page(0)

    def switch_sub_page(self, index):
        self.sub_stacked_widget.setCurrentIndex(index)
        for btn, idx in self.nav_buttons:
            btn.setChecked(idx == index)

    def _create_placeholder_page(self, title):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(15, 15, 15, 15)
        lbl = QLabel(title)
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl.setStyleSheet("color: #666666; font-size: 18px; font-weight: bold;")
        layout.addWidget(lbl)
        return page

    def apply_styles(self):
        self.setStyleSheet("""
            #subSidebarFrame {
                background-color: #181818;
                border-right: 1px solid #1e1e1e;
            }
            #sidebarHeader {
                color: #ffffff;
                font-size: 24px;
                font-weight: bold;
                font-weight: bold;
                padding: 5px 8px 30px 8px;
            }
            #subSidebarFrame QPushButton {
                background-color: transparent;
                color: #aaaaaa;
                border: none;
                border-radius: 8px;
                padding: 10px 14px;
                font-size: 20px;
                font-weight: bold;
                text-align: left;
            }
            #subSidebarFrame QPushButton:hover {
                color: #ffffff;
                background-color: #1e1e1e;
            }
            #subSidebarFrame QPushButton:checked {
                background-color: #087fc9;
                color: #ffffff;
                font-weight: bolder;
            }
        """)