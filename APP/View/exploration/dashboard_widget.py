# -*- coding: utf-8 -*-

import json
import os
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QComboBox, QTableWidget, QTableWidgetItem, QHeaderView, QScrollArea
)
from PySide6.QtCharts import (
    QChart, QChartView, QBarSet, QBarSeries, QBarCategoryAxis,
    QValueAxis, QPieSeries
)
from PySide6.QtGui import QPainter, QColor


class DashboardWidget(QWidget):
    def __init__(self, json_path=os.path.join("exploration", "dashboard_data.json"), parent=None):
        super().__init__(parent)
        self.json_path = json_path
        self.data = self.load_data()

        self.setup_ui()
        self.apply_styles()
        self.refresh_dashboard()

    def load_data(self) -> dict:
        """ Charge directement les données de dashboard_data.json """
        if os.path.exists(self.json_path):
            try:
                with open(self.json_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, OSError) as e:
                print(f"[Dashboard] Erreur lecture JSON : {e}")

        return {
            "total_recette": 0,
            "nombre_ventes": 0,
            "ventes_par_date": {},
            "ventes_par_produit": {}
        }

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        container = QWidget()
        container_layout = QVBoxLayout(container)
        container_layout.setSpacing(15)

        # 1. KPIs du haut
        self.kpis_container = QHBoxLayout()
        self.kpis_container.setSpacing(12)
        container_layout.addLayout(self.kpis_container)

        # 2. Section Graphiques
        charts_layout = QHBoxLayout()
        charts_layout.setSpacing(15)

        charts_layout.addWidget(self.create_bar_chart_card(), stretch=2)
        charts_layout.addWidget(self.create_pie_chart_card(), stretch=1)

        container_layout.addLayout(charts_layout)

        # 3. Tableau Top Ventes
        container_layout.addWidget(self.create_top_sales_card())

        scroll.setWidget(container)
        main_layout.addWidget(scroll)

    # COMPOSANTS UI
    def update_kpis(self):
        # Nettoyage du layout KPI
        while self.kpis_container.count():
            child = self.kpis_container.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        ca = self.data.get("total_recette", 0)
        nb = self.data.get("nombre_ventes", 0)
        panier = ca / nb if nb > 0 else 0

        prods = self.data.get("ventes_par_produit", {})
        top_p = max(prods, key=prods.get) if prods else "-"

        self.kpis_container.addWidget(self._create_card("Recette Totale", f"{ca:,.0f} FCFA".replace(",", " "), "#087fc9"))
        self.kpis_container.addWidget(self._create_card("Nb Transactions", f"{nb}", "#2ecc71"))
        self.kpis_container.addWidget(self._create_card("Panier Moyen", f"{panier:,.0f} FCFA".replace(",", " "), "#f39c12"))
        self.kpis_container.addWidget(self._create_card("Top Produit", top_p, "#9b59b6"))

    def _create_card(self, title, value, color_accent):
        card = QFrame()
        card.setObjectName("dashboardCard")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(15, 12, 15, 12)

        lbl_title = QLabel(title)
        lbl_title.setStyleSheet("color: #aaaaaa; font-size: 12px; font-weight: bold;")

        lbl_val = QLabel(value)
        lbl_val.setStyleSheet(f"color: {color_accent}; font-size: 18px; font-weight: bold;")

        layout.addWidget(lbl_title)
        layout.addWidget(lbl_val)
        return card

    def create_bar_chart_card(self):
        card = QFrame()
        card.setObjectName("dashboardCard")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(15, 15, 15, 15)

        header_layout = QHBoxLayout()
        lbl_title = QLabel("Évolution des Ventes")
        lbl_title.setStyleSheet("color: #ffffff; font-size: 14px; font-weight: bold;")

        self.lbl_ca_periode = QLabel("")
        self.lbl_ca_periode.setStyleSheet("""
            background-color: #1a2733;
            color: #087fc9;
            font-size: 12px;
            font-weight: bold;
            padding: 4px 10px;
            border: 1px solid #087fc9;
            border-radius: 12px;
            margin-left: 10px;
        """)

        self.combo_periode = QComboBox()
        self.combo_periode.addItems(["Toutes les dates"])
        self.combo_periode.setCurrentIndex(0)

        header_layout.addWidget(lbl_title)
        header_layout.addWidget(self.lbl_ca_periode)
        header_layout.addStretch()
        header_layout.addWidget(self.combo_periode)

        layout.addLayout(header_layout)

        self.chart = QChart()
        self.chart.setBackgroundVisible(False)
        self.chart.legend().setVisible(False)

        self.chart_view = QChartView(self.chart)
        self.chart_view.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.chart_view.setMinimumHeight(280)

        layout.addWidget(self.chart_view)
        return card

    def create_pie_chart_card(self):
        card = QFrame()
        card.setObjectName("dashboardCard")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(15, 15, 15, 15)

        lbl_title = QLabel("Ventes par Produit")
        lbl_title.setStyleSheet("color: #ffffff; font-size: 14px; font-weight: bold;")
        layout.addWidget(lbl_title)

        self.pie_chart = QChart()
        self.pie_chart.setBackgroundVisible(False)

        legend = self.pie_chart.legend()
        legend.setVisible(True)
        legend.setAlignment(Qt.AlignmentFlag.AlignRight)
        legend.setLabelBrush(QColor("#aaaaaa"))

        self.pie_view = QChartView(self.pie_chart)
        self.pie_view.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.pie_view.setMinimumHeight(280)

        layout.addWidget(self.pie_view)
        return card

    def create_top_sales_card(self):
        card = QFrame()
        card.setObjectName("dashboardCard")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(15, 15, 15, 15)

        lbl_title = QLabel("Top Produits Vendus")
        lbl_title.setStyleSheet("color: #ffffff; font-size: 14px; font-weight: bold; margin-bottom: 5px;")
        layout.addWidget(lbl_title)

        self.table = QTableWidget()
        headers = ["Produit", "Quantité Vendue"]
        self.table.setColumnCount(len(headers))
        self.table.setHorizontalHeaderLabels(headers)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        self.table.setFixedHeight(180)
        layout.addWidget(self.table)
        return card

    # RAFRAÎCHISSEMENT DES DONNÉES

    def refresh_dashboard(self):
        self.data = self.load_data()
        self.update_kpis()
        self.update_bar_chart()
        self.update_pie_chart()
        self.update_top_table()

    def update_bar_chart(self):
        self.chart.removeAllSeries()
        for axis in self.chart.axes():
            self.chart.removeAxis(axis)

        ventes_date = self.data.get("ventes_par_date", {})
        ca_total = sum(ventes_date.values())
        self.lbl_ca_periode.setText(f"Total : {ca_total:,.0f} FCFA".replace(",", " "))

        bar_set = QBarSet("Recette")
        bar_set.setColor(QColor("#087fc9"))

        categories = []
        max_val = 0

        for date_str, montant in sorted(ventes_date.items()):
            bar_set.append(montant)
            categories.append(date_str)
            if montant > max_val:
                max_val = montant

        series = QBarSeries()
        series.append(bar_set)
        series.setLabelsVisible(True)
        series.setLabelsPosition(QBarSeries.LabelsPosition.LabelsOutsideEnd)

        self.chart.addSeries(series)

        axis_x = QBarCategoryAxis()
        axis_x.append(categories)
        axis_x.setLabelsBrush(QColor("#aaaaaa"))
        self.chart.addAxis(axis_x, Qt.AlignmentFlag.AlignBottom)
        series.attachAxis(axis_x)

        axis_y = QValueAxis()
        axis_y.setRange(0, (max_val * 1.25) if max_val > 0 else 100)
        axis_y.setLabelsBrush(QColor("#aaaaaa"))
        self.chart.addAxis(axis_y, Qt.AlignmentFlag.AlignLeft)
        series.attachAxis(axis_y)

    def update_pie_chart(self):
        self.pie_chart.removeAllSeries()

        prods = self.data.get("ventes_par_produit", {})
        total_qte = sum(prods.values()) or 1

        series = QPieSeries()
        series.setPieSize(0.65)

        colors = ["#087fc9", "#f39c12", "#2ecc71", "#9b59b6", "#e74c3c", "#1abc9c"]

        for i, (p_nom, qte) in enumerate(sorted(prods.items(), key=lambda x: x[1], reverse=True)[:6]):
            pct = (qte / total_qte) * 100
            slice_pie = series.append(f"{p_nom} ({pct:.1f}%)", qte)
            slice_pie.setColor(QColor(colors[i % len(colors)]))
            slice_pie.setLabelBrush(QColor("#ffffff"))

        self.pie_chart.addSeries(series)

    def update_top_table(self): 
        prods = self.data.get("ventes_par_produit", {})
        sorted_prods = sorted(prods.items(), key=lambda x: x[1], reverse=True)

        self.table.setRowCount(len(sorted_prods))

        for row, (nom, qte) in enumerate(sorted_prods):
            self.table.setItem(row, 0, QTableWidgetItem(nom))

            item_q = QTableWidgetItem(str(qte))
            item_q.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 1, item_q)

    def apply_styles(self):
        self.setStyleSheet("""
            #dashboardCard {
                background-color: #252525;
                border: 1px solid #333333;
                border-radius: 8px;
            }
            QComboBox {
                background-color: #303030;
                color: #ffffff;
                border: 1px solid #414141;
                border-radius: 6px;
                padding: 4px 8px;
            }
            QTableWidget {
                background-color: #1e1e1e;
                color: #ffffff;
                border: 1px solid #333333;
                border-radius: 6px;
                gridline-color: #333333;
            }
            QHeaderView::section {
                background-color: #2b2b2b;
                color: #087fc9;
                font-weight: bold;
                border: none;
                padding: 4px;
            }
        """)