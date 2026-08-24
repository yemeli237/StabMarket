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
        # Layout principal
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background-color: #121212; }")
        
        container = QWidget()
        container.setStyleSheet("background-color: #121212;")
        main_layout = QVBoxLayout(container)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)

        # en tetet
        header_layout = QHBoxLayout()
        title_box = QVBoxLayout()
        
        lbl_title = QLabel("Historique des ventes")
        lbl_title.setStyleSheet("font-size: 22px; font-weight: bold; color: #ffffff;")
        lbl_subtitle = QLabel("Consultez, analysez et gérez l’ensemble des ventes effectuées sur Stab-Market.")
        lbl_subtitle.setStyleSheet("font-size: 12px; color: #aaaaaa;")
        
        title_box.addWidget(lbl_title)
        title_box.addWidget(lbl_subtitle)
        header_layout.addLayout(title_box)

        header_layout.addStretch()

        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText("N° Vente, Produit, Client, Vendeur...")
        self.txt_search.setFixedWidth(280)
        
        self.btn_export = QPushButton("Exporter l'historique")
        self.btn_export.setCursor(Qt.CursorShape.PointingHandCursor)

        header_layout.addWidget(self.txt_search)
        header_layout.addWidget(self.btn_export)
        main_layout.addLayout(header_layout)

        #  Filtre
        filter_card = QFrame()
        filter_card.setStyleSheet("QFrame { background-color: #1e1e1e; border-radius: 8px; padding: 10px; }")
        filter_layout = QHBoxLayout(filter_card)
        filter_layout.setSpacing(10)

        filter_layout.addWidget(QLabel("Du :"))
        self.dt_start = QDateEdit(QDate.currentDate().addDays(-30))
        self.dt_start.setCalendarPopup(True)

        filter_layout.addWidget(QLabel("Au :"))
        self.dt_end = QDateEdit(QDate.currentDate())
        self.dt_end.setCalendarPopup(True)

        self.cmb_preset = QComboBox()
        self.cmb_preset.addItems(["Période personnalisée", "Aujourd’hui", "7 derniers jours", "30 derniers jours", "Ce mois", "Cette année"])

        self.cmb_vendeur = QComboBox()
        self.cmb_vendeur.addItems(["Tous les vendeurs"])

        self.cmb_paiement = QComboBox()
        self.cmb_paiement.addItems(["Tous les modes", "Espèces", "Mobile Money", "Carte bancaire", "Autres"])

        self.cmb_statut = QComboBox()
        self.cmb_statut.addItems(["Tous les statuts", "Payée", "Annulée"])

        self.btn_reset_filters = QPushButton("Réinitialiser")
        self.btn_reset_filters.setCursor(Qt.CursorShape.PointingHandCursor)

        for w in [self.dt_start, self.dt_end, self.cmb_preset, self.cmb_vendeur, self.cmb_paiement, self.cmb_statut, self.btn_reset_filters]:
            filter_layout.addWidget(w)

        main_layout.addWidget(filter_card)

        #  CARTES STATISTIQUES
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

        # GRAPHIQUE PRINCIPAL
        chart_card = QFrame()
        chart_card.setStyleSheet("QFrame { background-color: #1e1e1e; border-radius: 8px; padding: 15px; }")
        chart_vbox = QVBoxLayout(chart_card)

        chart_header = QHBoxLayout()
        lbl_chart_title = QLabel("Évolution du chiffre d'affaires & bénéfice")
        lbl_chart_title.setStyleSheet("font-size: 15px; font-weight: bold; color: #ffffff;")
        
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

        #  Top Produits & Modes de Paiement)
        sec_charts_layout = QHBoxLayout()
        sec_charts_layout.setSpacing(15)

        # Top Produits
        top_prod_card = QFrame()
        top_prod_card.setStyleSheet("QFrame { background-color: #1e1e1e; border-radius: 8px; padding: 15px; }")
        top_prod_vbox = QVBoxLayout(top_prod_card)
        lbl_top_title = QLabel("Produits les plus vendus (Top 5)")
        lbl_top_title.setStyleSheet("font-size: 14px; font-weight: bold; color: #ffffff;")
        top_prod_vbox.addWidget(lbl_top_title)

        self.chart_top_products = QChart()
        self.chart_top_products.setBackgroundVisible(False)
        self.chart_top_products.legend().hide()
        self.chart_view_top = QChartView(self.chart_top_products)
        self.chart_view_top.setMinimumHeight(220)
        top_prod_vbox.addWidget(self.chart_view_top)

        # Modes de paiements
        pay_card = QFrame()
        pay_card.setStyleSheet("QFrame { background-color: #1e1e1e; border-radius: 8px; padding: 15px; }")
        pay_vbox = QVBoxLayout(pay_card)
        lbl_pay_title = QLabel("Répartition des modes de paiement")
        lbl_pay_title.setStyleSheet("font-size: 14px; font-weight: bold; color: #ffffff;")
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

        #  Historique des ventes
        tbl_card = QFrame()
        tbl_card.setStyleSheet("QFrame { background-color: #1e1e1e; border-radius: 8px; padding: 15px; }")
        tbl_vbox = QVBoxLayout(tbl_card)

        lbl_tbl_title = QLabel("Liste détaillée des transactions")
        lbl_tbl_title.setStyleSheet("font-size: 15px; font-weight: bold; color: #ffffff;")
        tbl_vbox.addWidget(lbl_tbl_title)

        self.table_sales = QTableWidget()
        self.table_sales.setColumnCount(11)
        self.table_sales.setHorizontalHeaderLabels([
            "N° Vente", "Date", "Heure", "Client", "Produits", "Qté", 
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
        frame.setStyleSheet("QFrame { background-color: #1e1e1e; border-radius: 8px; padding: 15px; }")
        layout = QVBoxLayout(frame)
        
        lbl_t = QLabel(title)
        lbl_t.setStyleSheet("font-size: 12px; color: #aaaaaa; border: none;")
        
        lbl_v = QLabel(val)
        lbl_v.setStyleSheet("font-size: 18px; font-weight: bold; color: #ffffff; border: none;")
        
        lbl_e = QLabel(evol)
        lbl_e.setStyleSheet("font-size: 11px; color: #28a745; border: none;")

        layout.addWidget(lbl_t)
        layout.addWidget(lbl_v)
        layout.addWidget(lbl_e)
        return {"frame": frame, "val": lbl_v, "evol": lbl_e}

    def apply_global_styles(self):
        self.setStyleSheet("""
            QLineEdit, QComboBox, QDateEdit {
                background-color: #2b2b2b;
                color: #ffffff;
                border: 1px solid #444444;
                border-radius: 4px;
                padding: 6px;
            }
            QLabel { color: #cccccc; }
            QPushButton {
                background-color: #087fc9;
                color: #ffffff;
                font-weight: bold;
                border: none;
                border-radius: 4px;
                padding: 6px 12px;
            }
            QPushButton:hover { background-color: #0667a5; }
            QTableWidget {
                background-color: #181818;
                color: #ffffff;
                gridline-color: #2b2b2b;
                border: 1px solid #2b2b2b;
                border-radius: 4px;
            }
            QHeaderView::section {
                background-color: #252526;
                color: #aaaaaa;
                padding: 8px;
                font-weight: bold;
                border: none;
            }
        """)


# BOITE DE DialOGue DE DETAIL D'UNE VENTE
class SaleDetailDialog(QDialog):
    def __init__(self, sale_data, parent=None):
        super().__init__(parent)
        self.sale_data = sale_data
        self.setWindowTitle(f"Détails de la vente #{sale_data.get('id_vente', 'N/A')}")
        self.resize(650, 520)
        self.setStyleSheet("background-color: #1e1e1e; color: #ffffff;")
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        #  Extraction des données selon votre structure JSON
        id_vente = self.sale_data.get("id_vente", "N/A")
        date_heure = self.sale_data.get("date", "N/A")
        client = self.sale_data.get("client", "Client Anonyme")
        vendeur = self.sale_data.get("vendeur", "Admin")
        mode_paiement = self.sale_data.get("mode_paiement") or self.sale_data.get("paiement", "Espèces")
        statut = self.sale_data.get("statut", "Payée")
        
        items = self.sale_data.get("articles") or self.sale_data.get("items", [])
        remise = self.sale_data.get("remise", 0)
        total = self.sale_data.get("total", 0)
        benefice_total = self.sale_data.get("benefice_total", 0)

        #  Infos Générales
        info_grid = QGridLayout()
        info_grid.setHorizontalSpacing(20)
        info_grid.setVerticalSpacing(8)

        info_grid.addWidget(QLabel(f"<b>N° Vente:</b> <font color='#087fc9'>{id_vente}</font>"), 0, 0)
        info_grid.addWidget(QLabel(f"<b>Date/Heure:</b> {date_heure}"), 0, 1)
        info_grid.addWidget(QLabel(f"<b>Client:</b> {client}"), 1, 0)
        info_grid.addWidget(QLabel(f"<b>Vendeur:</b> {vendeur}"), 1, 1)
        info_grid.addWidget(QLabel(f"<b>Mode de Paiement:</b> {mode_paiement}"), 2, 0)
        
        color_statut = "#28a745" if statut == "Payée" else "#dc3545"
        info_grid.addWidget(QLabel(f"<b>Statut:</b> <font color='{color_statut}'>{statut}</font>"), 2, 1)
        
        layout.addLayout(info_grid)

        #  Tableau des articles 
        table = QTableWidget()
        table.setColumnCount(4)
        table.setHorizontalHeaderLabels(["Produit", "Quantité", "Prix Unitaire (FCFA)", "Bénéfice (FCFA)"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)

        table.setStyleSheet("""
            QTableWidget {
                background-color: #121212;
                color: #ffffff;
                gridline-color: #333333;
                border: 1px solid #333333;
                border-radius: 4px;
            }
            QHeaderView::section {
                background-color: #2b2b2b;
                color: #087fc9;
                font-weight: bold;
                padding: 6px;
                border: 1px solid #333333;
            }
            QTableWidget::item {
                padding: 4px;
            }
        """)

        table.setRowCount(len(items))
        for row, item in enumerate(items):
            nom_prod = item.get("nom", "Inconnu")
            qte = item.get("quantite", 0)
            
            # Récupération de prix_vente et benefice selon votre JSON
            pu_vente = item.get("prix_vente") or item.get("prix_unitaire", 0)
            benefice_item = item.get("benefice", 0)

            item_nom = QTableWidgetItem(str(nom_prod))
            item_qte = QTableWidgetItem(str(qte))
            item_pu = QTableWidgetItem(f"{pu_vente:,.0f}".replace(",", " "))
            
            # Formatage du bénéfice en vert ou rouge
            item_ben = QTableWidgetItem(f"{benefice_item:,.0f}".replace(",", " "))
            item_ben.setForeground(QColor("#28a745") if benefice_item >= 0 else QColor("#dc3545"))

            item_qte.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            item_pu.setTextAlignment(Qt.AlignmentFlag.AlignRight)
            item_ben.setTextAlignment(Qt.AlignmentFlag.AlignRight)

            table.setItem(row, 0, item_nom)
            table.setItem(row, 1, item_qte)
            table.setItem(row, 2, item_pu)
            table.setItem(row, 3, item_ben)

        layout.addWidget(table)

        # 4. Totaux & Bénéfice global
        totaux_box = QVBoxLayout()
        totaux_box.setSpacing(4)
        
        # lbl_remise = QLabel(f"Remise : {remise:,.0f} FCFA".replace(",", " "))
        # lbl_remise.setStyleSheet("font-size: 12px; color: #aaaaaa;")
        
        lbl_ben_tot = QLabel(f"Bénéfice Total : {benefice_total:,.0f} FCFA".replace(",", " "))
        lbl_ben_tot.setStyleSheet("font-size: 14px; font-weight: bold; color: #087fc9;")

        lbl_tot = QLabel(f"TOTAL : {total:,.0f} FCFA".replace(",", " "))
        lbl_tot.setStyleSheet("font-size: 18px; font-weight: bold; color: #28a745;")
        
        # totaux_box.addWidget(lbl_remise)
        totaux_box.addWidget(lbl_ben_tot)
        totaux_box.addWidget(lbl_tot)
        totaux_box.setAlignment(Qt.AlignmentFlag.AlignRight)
        
        layout.addLayout(totaux_box)

        # 5. Bouton Fermer
        btn_close = QPushButton("Fermer")
        btn_close.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_close.setStyleSheet("""
            QPushButton {
                background-color: #087fc9;
                color: #ffffff;
                font-weight: bold;
                padding: 8px 20px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #0667a5;
            }
        """)
        btn_close.clicked.connect(self.accept)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_layout.addWidget(btn_close)
        
        layout.addLayout(btn_layout)