from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, 
    QComboBox, QFrame, QAbstractItemView, QDateEdit, QScrollArea,
    QDialog, QGridLayout
)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QColor, QFont
from PySide6.QtCharts import QChart, QChartView, QLineSeries, QBarSeries, QBarSet, QPieSeries, QBarCategoryAxis, QValueAxis


class HistoriqueWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()

    def setup_ui(self):
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setObjectName("MainScroll")
        
        container = QWidget()
        container.setObjectName("ScrollContainer")
        
        main_layout = QVBoxLayout(container)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)

        # En tete
        header_layout = QHBoxLayout()
        title_box = QVBoxLayout()
        
        lbl_title = QLabel("Historique des ventes")
        lbl_title.setObjectName("TitleLabel")
        
        lbl_subtitle = QLabel("Consultez, analysez et gérez l'ensemble des ventes effectuées sur Stab-Market.")
        lbl_subtitle.setObjectName("SubtitleLabel")
        
        title_box.addWidget(lbl_title)
        title_box.addWidget(lbl_subtitle)
        header_layout.addLayout(title_box)

        header_layout.addStretch()

        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText("N° Vente, Produit, Client, Téléphone, Localisation, Vendeur...")
        self.txt_search.setFixedWidth(320)
        
        self.btn_export = QPushButton("Exporter l'historique")
        self.btn_export.setProperty("class", "PrimaryBtn")
        self.btn_export.setCursor(Qt.CursorShape.PointingHandCursor)

        header_layout.addWidget(self.txt_search)
        header_layout.addWidget(self.btn_export)
        main_layout.addLayout(header_layout)

        # Filtre
        filter_card = QFrame()
        filter_card.setProperty("class", "Card")
        filter_layout = QHBoxLayout(filter_card)
        filter_layout.setSpacing(10)

        lbl_du = QLabel("Du :")
        lbl_du.setProperty("class", "FieldLabel")
        filter_layout.addWidget(lbl_du)

        self.dt_start = QDateEdit(QDate.currentDate().addDays(-30))
        self.dt_start.setCalendarPopup(True)

        lbl_au = QLabel("Au :")
        lbl_au.setProperty("class", "FieldLabel")
        filter_layout.addWidget(lbl_au)

        self.dt_end = QDateEdit(QDate.currentDate())
        self.dt_end.setCalendarPopup(True)

        self.cmb_preset = QComboBox()
        self.cmb_preset.addItems(["Période personnalisée", "Aujourd'hui", "7 derniers jours", "30 derniers jours", "Ce mois", "Cette année"])

        self.cmb_vendeur = QComboBox()
        self.cmb_vendeur.addItems(["Tous les vendeurs"])

        self.cmb_paiement = QComboBox()
        self.cmb_paiement.addItems(["Tous les modes", "Espèces", "Mobile Money", "Carte bancaire", "Autres"])

        self.cmb_statut = QComboBox()
        self.cmb_statut.addItems(["Tous les statuts", "Payée", "Annulée"])

        self.btn_reset_filters = QPushButton("Réinitialiser")
        self.btn_reset_filters.setObjectName("BtnReset")
        self.btn_reset_filters.setCursor(Qt.CursorShape.PointingHandCursor)

        for w in [self.dt_start, self.dt_end, self.cmb_preset, self.cmb_vendeur, self.cmb_paiement, self.cmb_statut, self.btn_reset_filters]:
            filter_layout.addWidget(w)

        main_layout.addWidget(filter_card)

        # Cartes KPI
        kpi_layout = QHBoxLayout()
        kpi_layout.setSpacing(15)

        self.card_ca = self.create_kpi_card("Chiffre d'affaires", "0 FCFA", "+0%")
        self.card_nb_ventes = self.create_kpi_card("Nombre de ventes", "0", "+0%")
        self.card_benefice = self.create_kpi_card("Bénéfice", "0 FCFA", "+0%")
        self.card_panier_moyen = self.create_kpi_card("Panier moyen", "0 FCFA", "+0%")

        kpi_layout.addWidget(self.card_ca["frame"])
        kpi_layout.addWidget(self.card_nb_ventes["frame"])
        kpi_layout.addWidget(self.card_benefice["frame"])
        kpi_layout.addWidget(self.card_panier_moyen["frame"])

        main_layout.addLayout(kpi_layout)

        # Graphique principal
        chart_card = QFrame()
        chart_card.setProperty("class", "Card")
        chart_vbox = QVBoxLayout(chart_card)

        chart_header = QHBoxLayout()
        lbl_chart_title = QLabel("Évolution du chiffre d'affaires & bénéfice")
        lbl_chart_title.setObjectName("SectionTitle")
        
        self.cmb_chart_granularity = QComboBox()
        self.cmb_chart_granularity.addItems(["Par jour", "Par semaine", "Par mois", "Par année"])
        
        chart_header.addWidget(lbl_chart_title)
        chart_header.addStretch()
        chart_header.addWidget(self.cmb_chart_granularity)
        chart_vbox.addLayout(chart_header)

        self.chart_evolution = QChart()
        self.chart_evolution.setBackgroundVisible(False)
        self.chart_evolution.legend().setLabelBrush(QColor("#ffffff"))

        self.chart_view_evolution = QChartView(self.chart_evolution)
        self.chart_view_evolution.setMinimumHeight(300)
        chart_vbox.addWidget(self.chart_view_evolution)

        main_layout.addWidget(chart_card)

        # Top Produits & Modes de Paiement
        sec_charts_layout = QHBoxLayout()
        sec_charts_layout.setSpacing(15)

        # Top Produits
        top_prod_card = QFrame()
        top_prod_card.setProperty("class", "Card")
        top_prod_vbox = QVBoxLayout(top_prod_card)
        lbl_top_title = QLabel("Produits les plus vendus (Top 5)")
        lbl_top_title.setObjectName("SectionTitle")
        top_prod_vbox.addWidget(lbl_top_title)

        self.chart_top_products = QChart()
        self.chart_top_products.setBackgroundVisible(False)
        self.chart_top_products.legend().hide()
        self.chart_view_top = QChartView(self.chart_top_products)
        self.chart_view_top.setMinimumHeight(220)
        top_prod_vbox.addWidget(self.chart_view_top)

        # Modes de paiement
        pay_card = QFrame()
        pay_card.setProperty("class", "Card")
        pay_vbox = QVBoxLayout(pay_card)
        lbl_pay_title = QLabel("Répartition des modes de paiement")
        lbl_pay_title.setObjectName("SectionTitle")
        pay_vbox.addWidget(lbl_pay_title)

        self.chart_payment = QChart()
        self.chart_payment.setBackgroundVisible(False)
        self.chart_payment.legend().setLabelBrush(QColor("#ffffff"))
        self.chart_view_pay = QChartView(self.chart_payment)
        self.chart_view_pay.setMinimumHeight(220)
        pay_vbox.addWidget(self.chart_view_pay)

        sec_charts_layout.addWidget(top_prod_card, stretch=1)
        sec_charts_layout.addWidget(pay_card, stretch=1)
        main_layout.addLayout(sec_charts_layout)

        # Tableau historique des ventes
        tbl_card = QFrame()
        tbl_card.setProperty("class", "Card")
        tbl_vbox = QVBoxLayout(tbl_card)

        lbl_tbl_title = QLabel("Liste détaillée des transactions")
        lbl_tbl_title.setObjectName("SectionTitle")
        tbl_vbox.addWidget(lbl_tbl_title)

        self.table_sales = QTableWidget()
        self.table_sales.setColumnCount(11)
        self.table_sales.setHorizontalHeaderLabels([
            "N° Vente", "Date", "Heure", "Client", "Produits", "Quantité", 
            "Total", "Paiement", "Vendeur", "Statut", "Actions"
        ])
        self.table_sales.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table_sales.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table_sales.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table_sales.setMinimumHeight(350)
        tbl_vbox.addWidget(self.table_sales)

        main_layout.addWidget(tbl_card)

        scroll.setWidget(container)
        outer_layout.addWidget(scroll)

        # Style Global
        self.apply_global_styles()

    def create_kpi_card(self, title, val, evol):
        frame = QFrame()
        frame.setProperty("class", "Card")
        layout = QVBoxLayout(frame)
        
        lbl_t = QLabel(title)
        lbl_t.setProperty("class", "FieldLabel")
        
        lbl_v = QLabel(val)
        lbl_v.setObjectName("KpiValue")
        
        lbl_e = QLabel(evol)
        if evol.startswith("-"):
            lbl_e.setObjectName("StatusBadgeInactive")
        else:
            lbl_e.setObjectName("StatusBadgeActive")

        layout.addWidget(lbl_t)
        layout.addWidget(lbl_v)
        layout.addWidget(lbl_e, 0, Qt.AlignmentFlag.AlignLeft)
        return {"frame": frame, "val": lbl_v, "evol": lbl_e}

    def apply_global_styles(self):
        self.setStyleSheet("""
            /* --- FOND ET CONTENEURS --- */
            QWidget#ScrollContainer, QScrollArea#MainScroll {
                background-color: #1e1e1e;
                border: none;
            }
            QWidget {
                background-color: #1e1e1e;
                color: #ffffff;
                font-family: "Segoe UI", -apple-system, sans-serif;
            }

            /* --- CARTE / CONTENEUR --- */
            QFrame.Card {
                background-color: #252525;
                border: 1px solid #333333;
                border-radius: 12px;
                padding: 12px;
            }

            /* --- LABELS ET TYPOGRAPHIE --- */
            QLabel#TitleLabel {
                color: #ffffff;
                font-size: 30px;
                font-weight: 800;
                letter-spacing: 0.2px;
                background-color: transparent;
            }
            QLabel#SubtitleLabel {
                color: #aaaaaa;
                font-size: 14px;
                background-color: transparent;
            }
            QLabel#SectionTitle {
                color: #ffffff;
                font-size: 18px;
                font-weight: 700;
                letter-spacing: 0.3px;
                background-color: transparent;
            }
            QLabel.FieldLabel {
                color: #aaaaaa;
                font-size: 13px;
                font-weight: 700;
                letter-spacing: 0.5px;
                background-color: transparent;
            }
            QLabel#KpiValue {
                color: #ffffff;
                font-size: 22px;
                font-weight: 800;
                background-color: transparent;
                margin-top: 4px;
                margin-bottom: 4px;
            }

            /* --- BADGES (RÔLE ET STATUTS) --- */
            QLabel#RoleBadge {
                background-color: #1a1a1a;
                color: #087fc9;
                border: 1px solid #087fc9;
                border-radius: 10px;
                padding: 3px 10px;
                font-size: 12px;
                font-weight: bold;
            }
            QLabel#StatusBadgeActive {
                background-color: #18301f;
                color: #4caf50;
                border: 1px solid #2e7d32;
                border-radius: 10px;
                padding: 3px 10px;
                font-size: 12px;
                font-weight: bold;
            }
            QLabel#StatusBadgeInactive {
                background-color: #381a1a;
                color: #ff5252;
                border: 1px solid #7d2e2e;
                border-radius: 10px;
                padding: 3px 10px;
                font-size: 12px;
                font-weight: bold;
            }

            /* --- CHAMPS DE SAISIE & COMBOBOX --- */
            QLineEdit, QComboBox, QDateEdit {
                background-color: #1e1e1e;
                color: #ffffff;
                border: 1px solid #3c3c3c;
                border-radius: 6px;
                padding: 8px 12px;
                font-size: 13px;
            }
            QLineEdit:hover, QComboBox:hover, QDateEdit:hover {
                border: 1px solid #555555;
            }
            QLineEdit:focus, QComboBox:focus, QDateEdit:focus {
                border: 1px solid #087fc9;
                background-color: #222222;
            }

            /* Stylisation QComboBox */
            QComboBox::drop-down {
                border: none;
                width: 20px;
            }
            QComboBox QAbstractItemView {
                background-color: #252525;
                color: #ffffff;
                border: 1px solid #3c3c3c;
                selection-background-color: #087fc9;
                selection-color: #ffffff;
            }

            /* --- BOUTONS --- */
            QPushButton, QPushButton.PrimaryBtn {
                background-color: #087fc9;
                color: #ffffff;
                border: none;
                border-radius: 6px;
                padding: 8px 18px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover, QPushButton.PrimaryBtn:hover {
                background-color: #0b91df;
            }
            QPushButton:pressed, QPushButton.PrimaryBtn:pressed {
                background-color: #066ba8;
            }
            QPushButton:disabled, QPushButton.PrimaryBtn:disabled {
                background-color: #333333;
                color: #777777;
            }

            /* Bouton secondaire pour la réinitialisation */
            QPushButton#BtnReset {
                background-color: transparent;
                color: #aaaaaa;
                border: 1px solid #3c3c3c;
            }
            QPushButton#BtnReset:hover {
                background-color: #333333;
                color: #ffffff;
            }

            /* --- TABLEAU --- */
            QTableWidget {
                background-color: #181818;
                color: #ffffff;
                gridline-color: #2a2a2a;
                border: 1px solid #333333;
                border-radius: 6px;
                outline: none;
            }
            QTableWidget::item:selected {
                background-color: #087fc9;
                color: #ffffff;
            }
            QPushButton.TableActionBtn, QPushButton.TableActionBtnDanger {
                border: 1px solid #3c3c3c;
                border-radius: 4px;
                padding: 0px;
                font-size: 14px;
                min-width: 32px;
                max-width: 32px;
                min-height: 28px;
                max-height: 28px;
            }

            QPushButton.TableActionBtn {
                background-color: #2a2a2a;
                color: #ffffff;
            }
            QPushButton.TableActionBtn:hover {
                background-color: #087fc9;
                border-color: #087fc9;
            }

            QPushButton.TableActionBtnDanger {
                background-color: #2a2a2a;
                color: #ff5252;
            }
            QPushButton.TableActionBtnDanger:hover {
                background-color: #d32f2f;
                color: #ffffff;
                border-color: #d32f2f;
            }

            /* --- SCROLLBAR --- */
            QScrollBar:vertical {
                background-color: #1e1e1e;
                width: 10px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background-color: #333333;
                min-height: 20px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #087fc9;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)


# BOITE DE DIALOGUE DE DETAIL D'UNE VENTE
class SaleDetailDialog(QDialog):
    def __init__(self, sale_data, parent=None):
        super().__init__(parent)
        self.sale_data = sale_data
        self.setWindowTitle(f"Détails de la vente #{sale_data.get('id_vente', 'N/A')}")
        self.setMinimumSize(680, 540)
        self.setup_ui()
        self.apply_styles()

    def _extract_client_info(self, client_data) -> dict:
        """ Extrait les informations du client qu'il soit dict ou str """
        if isinstance(client_data, dict):
            return {
                "nom": client_data.get("nom", ""),
                "telephone": client_data.get("telephone", ""),
                "localisation": client_data.get("localisation", "")
            }
        elif isinstance(client_data, str) and client_data.strip():
            return {
                "nom": client_data,
                "telephone": "",
                "localisation": ""
            }
        return {
            "nom": "",
            "telephone": "",
            "localisation": ""
        }

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        # Extraction des données
        id_vente = self.sale_data.get("id_vente", "N/A")
        date_heure = self.sale_data.get("date", "N/A")
        
        # Extraire les informations du client
        client_info = self._extract_client_info(self.sale_data.get("client", {}))
        
        vendeur = self.sale_data.get("vendeur", "Admin")
        mode_paiement = self.sale_data.get("mode_paiement") or self.sale_data.get("paiement", "Espèces")
        statut = self.sale_data.get("statut", "Payée")
        
        items = self.sale_data.get("articles") or self.sale_data.get("items", [])
        total = self.sale_data.get("total", 0)
        benefice_total = self.sale_data.get("benefice_total", 0)

        # En-tête de la boîte de dialogue
        header_layout = QHBoxLayout()
        lbl_title = QLabel(f"Vente #{id_vente}")
        lbl_title.setObjectName("DialogTitle")
        
        lbl_statut = QLabel(statut)
        lbl_statut.setObjectName("StatusBadgeActive" if statut == "Payée" else "StatusBadgeInactive")
        
        header_layout.addWidget(lbl_title)
        header_layout.addWidget(lbl_statut)
        header_layout.addStretch()
        main_layout.addLayout(header_layout)

        # Carte d'informations générales
        info_card = QFrame()
        info_card.setProperty("class", "Card")
        info_layout = QVBoxLayout(info_card)
        info_layout.setSpacing(8)

        # Première ligne : Date et Mode de paiement
        row1 = QHBoxLayout()
        lbl_date = QLabel(f"<b>Date / Heure :</b> {date_heure}")
        lbl_date.setStyleSheet("background-color: #252525;")
        lbl_paiement = QLabel(f"<b>Mode de Paiement :</b> {mode_paiement}")
        lbl_paiement.setStyleSheet("background-color: #252525;")
        
        row1.addWidget(lbl_date)
        row1.addStretch()
        row1.addWidget(lbl_paiement)

        # Deuxième ligne : Client (nom)
        row2 = QHBoxLayout()
        client_nom = client_info["nom"] if client_info["nom"] else "Client Anonyme"
        lbl_client = QLabel(f"<b>Client :</b> {client_nom}")
        lbl_client.setStyleSheet("background-color: #252525;")
        lbl_vendeur = QLabel(f"<b>Vendeur :</b> {vendeur}")
        lbl_vendeur.setStyleSheet("background-color: #252525;")
        
        row2.addWidget(lbl_client)
        row2.addStretch()
        row2.addWidget(lbl_vendeur)

        info_layout.addLayout(row1)
        info_layout.addLayout(row2)

        # Troisième ligne : Téléphone et Localisation (si disponibles)
        if client_info["telephone"] or client_info["localisation"]:
            row3 = QHBoxLayout()
            
            if client_info["telephone"]:
                lbl_tel = QLabel(f"<b>Téléphone :</b> {client_info['telephone']}")
                lbl_tel.setStyleSheet("background-color: #252525;")
                row3.addWidget(lbl_tel)
            else:
                row3.addWidget(QLabel(""))
            
            row3.addStretch()
            
            if client_info["localisation"]:
                lbl_loc = QLabel(f"<b>Localisation :</b> {client_info['localisation']}")
                lbl_loc.setStyleSheet("background-color: #252525;")
                row3.addWidget(lbl_loc)
            else:
                row3.addWidget(QLabel(""))
            
            info_layout.addLayout(row3)

        main_layout.addWidget(info_card)

        # Tableau des articles
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Produit", "Quantité", "Prix Unitaire (FCFA)", "Bénéfice (FCFA)"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)

        self.table.setRowCount(len(items))
        for row, item in enumerate(items):
            nom_prod = item.get("nom", "Inconnu")
            qte = item.get("quantite", 0)
            pu_vente = item.get("prix_vente") or item.get("prix_unitaire", 0)
            benefice_item = item.get("benefice", 0)

            item_nom = QTableWidgetItem(str(nom_prod))
            item_qte = QTableWidgetItem(str(qte))
            item_pu = QTableWidgetItem(f"{pu_vente:,.0f}".replace(",", " "))
            item_ben = QTableWidgetItem(f"{benefice_item:,.0f}".replace(",", " "))

            item_qte.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            item_pu.setTextAlignment(Qt.AlignmentFlag.AlignRight)
            item_ben.setTextAlignment(Qt.AlignmentFlag.AlignRight)

            item_ben.setForeground(QColor("#4caf50") if benefice_item >= 0 else QColor("#ff5252"))

            self.table.setItem(row, 0, item_nom)
            self.table.setItem(row, 1, item_qte)
            self.table.setItem(row, 2, item_pu)
            self.table.setItem(row, 3, item_ben)

        main_layout.addWidget(self.table)

        # Section Totaux
        totaux_card = QFrame()
        totaux_card.setProperty("class", "Card")
        totaux_layout = QVBoxLayout(totaux_card)
        totaux_layout.setSpacing(4)

        lbl_ben_tot = QLabel(f"Bénéfice Total : {benefice_total:,.0f} FCFA".replace(",", " "))
        lbl_ben_tot.setObjectName("BeneficeLabel")

        lbl_tot = QLabel(f"TOTAL : {total:,.0f} FCFA".replace(",", " "))
        lbl_tot.setObjectName("TotalLabel")

        totaux_layout.addWidget(lbl_ben_tot)
        totaux_layout.addWidget(lbl_tot)
        totaux_layout.setAlignment(Qt.AlignmentFlag.AlignRight)
        
        main_layout.addWidget(totaux_card)

        # Boutons d'action
        btn_close = QPushButton("Fermer")
        btn_close.setProperty("class", "PrimaryBtn")
        btn_close.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_close.clicked.connect(self.accept)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_layout.addWidget(btn_close)
        
        main_layout.addLayout(btn_layout)

    def apply_styles(self):
        self.setStyleSheet("""
            QDialog {
                background-color: #1e1e1e;
                color: #ffffff;
                font-family: "Segoe UI", sans-serif;
            }

            QLabel#DialogTitle {
                background-color: #1e1e1e;
                font-size: 20px;
                font-weight: bold;
                color: #ffffff;
            }

            QFrame.Card {
                background-color: #252525;
                border: 1px solid #333333;
                border-radius: 8px;
                padding: 10px;
            }

            QLabel {
                background-color: #252525;
                color: #cccccc;
                font-size: 14px;
            }

            QLabel#BeneficeLabel {
                font-size: 14px;
                font-weight: bold;
                color: #087fc9;
            }

            QLabel#TotalLabel {
                font-size: 18px;
                font-weight: bold;
                color: #4caf50;
            }

            /* Badges */
            QLabel#StatusBadgeActive {
                background-color: #18301f;
                color: #4caf50;
                border: 1px solid #2e7d32;
                border-radius: 10px;
                padding: 2px 10px;
                font-size: 12px;
                font-weight: bold;
            }
            QLabel#StatusBadgeInactive {
                background-color: #381a1a;
                color: #ff5252;
                border: 1px solid #7d2e2e;
                border-radius: 10px;
                padding: 2px 10px;
                font-size: 12px;
                font-weight: bold;
            }

            /* Tableau */
            QTableWidget {
                background-color: #181818;
                color: #ffffff;
                gridline-color: #2a2a2a;
                border: 1px solid #333333;
                border-radius: 6px;
                outline: none;
            }
            QTableWidget::item {
                padding: 6px;
            }
            QTableWidget::item:selected {
                background-color: #087fc9;
                color: #ffffff;
            }
            QHeaderView::section {
                background-color: #252525;
                color: #aaaaaa;
                padding: 8px;
                font-weight: bold;
                font-size: 12px;
                border: none;
                border-bottom: 2px solid #333333;
            }

            /* Boutons */
            QPushButton.PrimaryBtn {
                background-color: #087fc9;
                color: #ffffff;
                border: none;
                border-radius: 6px;
                padding: 8px 24px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton.PrimaryBtn:hover {
                background-color: #0b91df;
            }
            QPushButton.PrimaryBtn:pressed {
                background-color: #066ba8;
            }
        """)