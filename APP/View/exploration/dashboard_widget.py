# -*- coding: utf-8 -*-

import json
import os
import sys
from pathlib import Path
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

# Ajouter le chemin pour accéder au translation_manager
sys.path.append(str(Path(__file__).resolve().parent.parent))
from settings.translation_manager import TranslationManager, tr


class DashboardWidget(QWidget):
    def __init__(self, json_path=os.path.join("exploration", "dashboard_data.json"), parent=None):
        super().__init__(parent)
        self.json_path = json_path
        self.translation_manager = TranslationManager()
        self.data = self.load_data()

        self.setup_ui()
        self.apply_styles()
        self.retranslate_ui()
        self.refresh_dashboard()

    def load_data(self) -> dict:
        """ Charge directement les données de dashboard_data.json """
        if os.path.exists(self.json_path):
            try:
                with open(self.json_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, OSError) as e:
                error_msg = tr("error_loading", "dashboard").format(error=e)
                print(error_msg)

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

    def retranslate_ui(self):
        """Met à jour tous les textes de l'interface selon la langue actuelle."""
        # Mettre à jour les titres des cartes
        if hasattr(self, 'lbl_bar_title'):
            self.lbl_bar_title.setText(tr("sales_evolution", "dashboard"))
        
        if hasattr(self, 'lbl_pie_title'):
            self.lbl_pie_title.setText(tr("sales_by_product", "dashboard"))
        
        if hasattr(self, 'lbl_table_title'):
            self.lbl_table_title.setText(tr("top_sold_products", "dashboard"))
        
        # Mettre à jour le combo des périodes
        if hasattr(self, 'combo_periode'):
            current_index = self.combo_periode.currentIndex()
            self.combo_periode.blockSignals(True)
            self.combo_periode.clear()
            self.combo_periode.addItem(tr("all_dates", "dashboard"))
            self.combo_periode.setCurrentIndex(current_index if current_index >= 0 else 0)
            self.combo_periode.blockSignals(False)
        
        # Mettre à jour les en-têtes du tableau
        if hasattr(self, 'table'):
            headers = [
                tr("product", "dashboard"),
                tr("quantity_sold", "dashboard")
            ]
            self.table.setHorizontalHeaderLabels(headers)
        
        # Rafraîchir les données avec les nouvelles traductions
        self.refresh_dashboard()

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
        top_p = max(prods, key=prods.get) if prods else tr("no_data", "dashboard")

        self.kpis_container.addWidget(self._create_card(
            tr("total_revenue", "dashboard"), 
            f"{ca:,.0f} FCFA".replace(",", " "), 
            "#087fc9"
        ))
        self.kpis_container.addWidget(self._create_card(
            tr("nb_transactions", "dashboard"), 
            f"{nb}", 
            "#2ecc71"
        ))
        self.kpis_container.addWidget(self._create_card(
            tr("average_cart", "dashboard"), 
            f"{panier:,.0f} FCFA".replace(",", " "), 
            "#f39c12"
        ))
        self.kpis_container.addWidget(self._create_card(
            tr("top_product", "dashboard"), 
            top_p, 
            "#9b59b6"
        ))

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
        self.lbl_bar_title = QLabel()
        self.lbl_bar_title.setStyleSheet("color: #ffffff; font-size: 14px; font-weight: bold;")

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
        self.combo_periode.setCurrentIndex(0)

        header_layout.addWidget(self.lbl_bar_title)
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

        self.lbl_pie_title = QLabel()
        self.lbl_pie_title.setStyleSheet("color: #ffffff; font-size: 14px; font-weight: bold;")
        layout.addWidget(self.lbl_pie_title)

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

        self.lbl_table_title = QLabel()
        self.lbl_table_title.setStyleSheet("color: #ffffff; font-size: 14px; font-weight: bold; margin-bottom: 5px;")
        layout.addWidget(self.lbl_table_title)

        self.table = QTableWidget()
        self.table.setColumnCount(2)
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
        
        # Formater le total avec la traduction
        total_text = tr("total_period", "dashboard").format(total=ca_total)
        self.lbl_ca_periode.setText(total_text)

        bar_set = QBarSet(tr("total_revenue", "dashboard"))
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
        
        # Mettre à jour les en-têtes avec la traduction
        headers = [
            tr("product", "dashboard"),
            tr("quantity_sold", "dashboard")
        ]
        self.table.setHorizontalHeaderLabels(headers)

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