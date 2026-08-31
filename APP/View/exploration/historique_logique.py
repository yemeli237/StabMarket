import json
import os
from datetime import datetime
from PySide6.QtWidgets import QMessageBox, QTableWidgetItem, QWidget, QHBoxLayout, QPushButton
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QColor
from PySide6.QtCharts import QLineSeries, QBarSeries, QBarSet, QPieSeries, QBarCategoryAxis, QValueAxis, QCategoryAxis

from exploration.historique_widget import SaleDetailDialog
from test_app.test_exportation import DataExporter


class HistoriqueLogique:
    MODES_PAIEMENT_AUTORISES = ["Espèces", "Mobile Money", "Carte Bancaire", "Autres"]

    def __init__(self, ui_widget, json_path="ventes.json"):
        self.ui = ui_widget
        self.json_path = json_path
        self.dashboard_path = os.path.join("exploration", "dashboard_data.json")

        self.setup_ui_components()
        self.connect_signals()
        self.load_and_refresh_all()

    def _extract_vendeur_name(self, vendeur_data) -> str:
        """ Extrait proprement le nom du vendeur qu'il soit dict ou str """
        if isinstance(vendeur_data, dict):
            return vendeur_data.get("fullname") or vendeur_data.get("username") or "Inconnu"
        elif isinstance(vendeur_data, str) and vendeur_data.strip():
            return vendeur_data
        return "Inconnu"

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

    def _get_client_display_name(self, client_data) -> str:
        """ Retourne le nom complet du client pour l'affichage """
        client_info = self._extract_client_info(client_data)
        parts = []
        
        if client_info["nom"]:
            parts.append(client_info["nom"])
        if client_info["telephone"]:
            parts.append(f"{client_info['telephone']}")
        if client_info["localisation"]:
            parts.append(f"{client_info['localisation']}")
        
        if not parts:
            return "Client Anonyme"
        
        return " | ".join(parts)

    def _get_client_search_string(self, client_data) -> str:
        """ Retourne une chaîne de recherche pour le client """
        client_info = self._extract_client_info(client_data)
        return f"{client_info['nom']} {client_info['telephone']} {client_info['localisation']}".lower()

    def setup_ui_components(self):
        """ Initialise la liste déroulante des modes de paiement """
        self.ui.cmb_paiement.blockSignals(True)
        self.ui.cmb_paiement.clear()
        self.ui.cmb_paiement.addItem("Tous les modes")
        for mode in self.MODES_PAIEMENT_AUTORISES:
            self.ui.cmb_paiement.addItem(mode)
        self.ui.cmb_paiement.blockSignals(False)

    def load_all_sales(self) -> list:
        """ Lit directement le fichier ventes.json mis à jour """
        if not os.path.exists(self.json_path):
            return []
        try:
            with open(self.json_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return []

    def save_all_sales(self, sales: list):
        """ Met à jour ventes.json et synchronise dashboard_data.json """
        with open(self.json_path, "w", encoding="utf-8") as f:
            json.dump(sales, f, ensure_ascii=False, indent=4)
        self.sync_dashboard_json(sales)

    def sync_dashboard_json(self, sales: list):
        """ Recalcule et met à jour exploration/dashboard_data.json """
        os.makedirs(os.path.dirname(self.dashboard_path), exist_ok=True)

        payees = [s for s in sales if s.get("statut", "Payée") == "Payée"]
        total_recette = sum(s.get("total", 0.0) for s in payees)
        nb_ventes = len(payees)

        ventes_par_date = {}
        ventes_par_produit = {}

        for s in payees:
            date_str = s.get("date", "").split(" ")[0]
            if date_str:
                ventes_par_date[date_str] = ventes_par_date.get(date_str, 0.0) + s.get("total", 0.0)

            items = s.get("articles") or s.get("items", [])
            for art in items:
                nom_p = art.get("nom")
                qte = art.get("quantite", 0)
                if nom_p:
                    ventes_par_produit[nom_p] = ventes_par_produit.get(nom_p, 0) + qte

        data_dashboard = {
            "derniere_mise_a_jour": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "total_recette": total_recette,
            "nombre_ventes": nb_ventes,
            "ventes_par_date": ventes_par_date,
            "ventes_par_produit": ventes_par_produit
        }

        with open(self.dashboard_path, "w", encoding="utf-8") as f:
            json.dump(data_dashboard, f, ensure_ascii=False, indent=4)

    def connect_signals(self):
        self.ui.dt_start.dateChanged.connect(self.load_and_refresh_all)
        self.ui.dt_end.dateChanged.connect(self.load_and_refresh_all)
        self.ui.cmb_preset.currentIndexChanged.connect(self.apply_preset_date)
        self.ui.cmb_vendeur.currentIndexChanged.connect(self.load_and_refresh_all)
        self.ui.cmb_paiement.currentIndexChanged.connect(self.load_and_refresh_all)
        self.ui.cmb_statut.currentIndexChanged.connect(self.load_and_refresh_all)
        self.ui.txt_search.textChanged.connect(self.load_and_refresh_all)
        self.ui.btn_reset_filters.clicked.connect(self.reset_filters)
        self.ui.cmb_chart_granularity.currentIndexChanged.connect(self.update_evolution_chart)
        self.ui.btn_export.clicked.connect(self.export_data)

    def apply_preset_date(self, idx):
        today = QDate.currentDate()
        if idx == 1:
            self.ui.dt_start.setDate(today)
            self.ui.dt_end.setDate(today)
        elif idx == 2:
            self.ui.dt_start.setDate(today.addDays(-7))
            self.ui.dt_end.setDate(today)
        elif idx == 3:
            self.ui.dt_start.setDate(today.addDays(-30))
            self.ui.dt_end.setDate(today)
        elif idx == 4:
            self.ui.dt_start.setDate(QDate(today.year(), today.month(), 1))
            self.ui.dt_end.setDate(today)
        elif idx == 5:
            self.ui.dt_start.setDate(QDate(today.year(), 1, 1))
            self.ui.dt_end.setDate(today)

    def reset_filters(self):
        self.ui.cmb_preset.setCurrentIndex(0)
        self.ui.dt_start.setDate(QDate.currentDate().addDays(-30))
        self.ui.dt_end.setDate(QDate.currentDate())
        self.ui.cmb_vendeur.setCurrentIndex(0)
        self.ui.cmb_paiement.setCurrentIndex(0)
        self.ui.cmb_statut.setCurrentIndex(0)
        self.ui.txt_search.clear()
        self.load_and_refresh_all()

    def get_filtered_sales(self) -> list:
        sales = self.load_all_sales()
        dt_s = self.ui.dt_start.date().toPython()
        dt_e = self.ui.dt_end.date().toPython()
        vendeur_filter = self.ui.cmb_vendeur.currentText()
        paiement_filter = self.ui.cmb_paiement.currentText()
        statut_filter = self.ui.cmb_statut.currentText()
        search = self.ui.txt_search.text().strip().lower()

        filtered = []
        vendeurs_set = set()

        for s in sales:
            v_name = self._extract_vendeur_name(s.get("vendeur"))
            vendeurs_set.add(v_name)

            s_date_str = s.get("date", "").split(" ")[0]
            try:
                s_date = datetime.strptime(s_date_str, "%Y-%m-%d").date()
            except ValueError:
                continue

            s_mode_paiement = s.get("mode_paiement") or s.get("paiement", "Espèces")
            s_statut = s.get("statut", "Payée")

            if not (dt_s <= s_date <= dt_e):
                continue
            if vendeur_filter != "Tous les vendeurs" and v_name != vendeur_filter:
                continue
            if paiement_filter != "Tous les modes" and s_mode_paiement != paiement_filter:
                continue
            if statut_filter != "Tous les statuts" and s_statut != statut_filter:
                continue

            items = s.get("articles") or s.get("items", [])
            prods = " ".join([i.get("nom", "") for i in items]).lower()
            
            # Recherche incluant les nouvelles informations client
            client_search = self._get_client_search_string(s.get("client", {}))
            
            if search and not (
                search in str(s.get("id_vente", "")).lower() or
                search in client_search or
                search in v_name.lower() or
                search in prods
            ):
                continue

            filtered.append(s)

        current_v = self.ui.cmb_vendeur.currentText()
        self.ui.cmb_vendeur.blockSignals(True)
        self.ui.cmb_vendeur.clear()
        self.ui.cmb_vendeur.addItem("Tous les vendeurs")
        for v in sorted(vendeurs_set):
            if v:
                self.ui.cmb_vendeur.addItem(v)
        self.ui.cmb_vendeur.setCurrentText(current_v)
        self.ui.cmb_vendeur.blockSignals(False)

        return filtered

    def load_and_refresh_all(self):
        filtered_sales = self.get_filtered_sales()
        self.update_kpis(filtered_sales)
        self.update_evolution_chart(filtered_sales)
        self.update_top_products_chart(filtered_sales)
        self.update_payment_chart(filtered_sales)
        self.populate_table(filtered_sales)

    def update_kpis(self, sales):
        payees = [s for s in sales if s.get("statut", "Payée") == "Payée"]
        ca = sum(s.get("total", 0.0) for s in payees)
        nb = len(payees)
        benef = sum(s.get("benefice_total", 0.0) for s in payees)
        pm = ca / nb if nb > 0 else 0

        self.ui.card_ca["val"].setText(f"{ca:,.0f} FCFA".replace(",", " "))
        self.ui.card_nb_ventes["val"].setText(str(nb))
        self.ui.card_benefice["val"].setText(f"{benef:,.0f} FCFA".replace(",", " "))
        self.ui.card_panier_moyen["val"].setText(f"{pm:,.0f} FCFA".replace(",", " "))

    def update_evolution_chart(self, sales=None):
        if not isinstance(sales, list):
            sales = self.get_filtered_sales()

        self.ui.chart_evolution.removeAllSeries()
        for ax in self.ui.chart_evolution.axes():
            self.ui.chart_evolution.removeAxis(ax)

        series_ca = QLineSeries()
        series_ca.setName("Chiffre d'affaires")
        series_ca.setColor(QColor("#087fc9"))

        series_ben = QLineSeries()
        series_ben.setName("Bénéfice")
        series_ben.setColor(QColor("#28a745"))

        dates_data = {}
        for s in sorted(sales, key=lambda x: x.get("date", "")):
            if s.get("statut", "Payée") != "Payée":
                continue
            d_str = s.get("date", "").split(" ")[0]
            dates_data.setdefault(d_str, {"ca": 0.0, "ben": 0.0})
            dates_data[d_str]["ca"] += s.get("total", 0.0)
            
            # Récupère benefice_total ou le calcule à partir des articles si absent
            ben_val = s.get(
                "benefice_total", 
                sum(item.get("benefice", 0.0) for item in s.get("articles", []))
            )
            dates_data[d_str]["ben"] += ben_val

        categories = list(dates_data.keys())
        max_val = 0

        for i, (d, val) in enumerate(dates_data.items()):
            series_ca.append(i, val["ca"])
            series_ben.append(i, val["ben"])
            max_val = max(max_val, val["ca"], val["ben"])

        self.ui.chart_evolution.addSeries(series_ca)
        self.ui.chart_evolution.addSeries(series_ben)

        axis_x = QBarCategoryAxis()
        axis_x.append(categories)
        axis_x.setLabelsBrush(QColor("#aaaaaa"))
        self.ui.chart_evolution.addAxis(axis_x, Qt.AlignmentFlag.AlignBottom)
        series_ca.attachAxis(axis_x)
        series_ben.attachAxis(axis_x)

        axis_y = QCategoryAxis()
        limit = (max_val * 1.2) if max_val > 0 else 100
        num_ticks = 6
        step = limit / (num_ticks - 1)

        for i in range(num_ticks):
            val = int(i * step)
            label = f"{val:,}".replace(",", " ") + " FCFA"
            axis_y.append(label, val)

        axis_y.setRange(0, limit)
        axis_y.setLabelsBrush(QColor("#aaaaaa"))
        
        self.ui.chart_evolution.addAxis(axis_y, Qt.AlignmentFlag.AlignLeft)
        series_ca.attachAxis(axis_y)
        series_ben.attachAxis(axis_y)

    def update_top_products_chart(self, sales):
        self.ui.chart_top_products.removeAllSeries()
        for ax in self.ui.chart_top_products.axes():
            self.ui.chart_top_products.removeAxis(ax)

        counts = {}
        for s in sales:
            if s.get("statut", "Payée") != "Payée":
                continue
            items = s.get("articles") or s.get("items", [])
            for item in items:
                nom = item.get("nom", "Inconnu")
                counts[nom] = counts.get(nom, 0) + item.get("quantite", 0)

        top_5 = sorted(counts.items(), key=lambda x: x[1], reverse=True)[:5]

        bar_set = QBarSet("Quantité")
        bar_set.setColor(QColor("#087fc9"))
        categories = []

        for nom, qte in reversed(top_5):
            bar_set.append(qte)
            categories.append(nom)

        series = QBarSeries()
        series.append(bar_set)
        self.ui.chart_top_products.addSeries(series)

        axis_y = QBarCategoryAxis()
        axis_y.append(categories)
        axis_y.setLabelsBrush(QColor("#ffffff"))
        self.ui.chart_top_products.addAxis(axis_y, Qt.AlignmentFlag.AlignLeft)
        series.attachAxis(axis_y)

    def update_payment_chart(self, sales):
        self.ui.chart_payment.removeAllSeries()

        modes = {m: 0.0 for m in self.MODES_PAIEMENT_AUTORISES}

        for s in sales:
            if s.get("statut", "Payée") != "Payée":
                continue
            p = s.get("mode_paiement") or s.get("paiement", "Espèces")
            if p in modes:
                modes[p] += s.get("total", 0.0)
            else:
                modes["Autres"] += s.get("total", 0.0)

        series = QPieSeries()
        series.setHoleSize(0.35)

        palette_couleurs = {
            "Espèces": QColor("#087fc9"),
            "Mobile Money": QColor("#ff9800"),
            "Carte Bancaire": QColor("#28a745"),
            "Autres": QColor("#6c757d")
        }

        for mode, val in modes.items():
            if val > 0:
                slice_ = series.append(f"{mode} ({val:,.0f} FCFA)".replace(",", " "), val)
                slice_.setBrush(palette_couleurs.get(mode, QColor("#6c757d")))
                slice_.setLabelBrush(QColor("#ffffff"))

        self.ui.chart_payment.addSeries(series)

    def populate_table(self, sales):
        self.ui.table_sales.setRowCount(0)

        for row, s in enumerate(sales):
            self.ui.table_sales.insertRow(row)

            id_vente = str(s.get("id_vente", "N/A"))
            dt_split = s.get("date", "").split(" ")
            date_str = dt_split[0] if len(dt_split) > 0 else ""
            time_str = dt_split[1] if len(dt_split) > 1 else ""

            # Extraire les informations du client
            client_info = self._extract_client_info(s.get("client", {}))
            client_display = self._get_client_display_name(s.get("client", {}))
            
            vendeur = self._extract_vendeur_name(s.get("vendeur"))
            mode_p = s.get("mode_paiement") or s.get("paiement") or "Espèces"
            statut = s.get("statut") or "Payée"

            items = s.get("articles") or s.get("items", [])
            items_str = ", ".join([i.get("nom", "") for i in items])
            qte_total = sum([i.get("quantite", 0) for i in items])

            tot_fmt = f"{s.get('total', 0.0):,.0f}".replace(",", " ")

            cols = [
                id_vente, date_str, time_str, client_display,
                items_str, str(qte_total), tot_fmt, mode_p,
                vendeur, statut
            ]

            for col, val in enumerate(cols):
                item = QTableWidgetItem(str(val))
                if col in (0, 1, 2, 7, 8, 9):
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                elif col in (5, 6):
                    item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
                self.ui.table_sales.setItem(row, col, item)

            sale_normalized = {
                "id_vente": id_vente,
                "date": s.get("date", ""),
                "client": client_info, 
                "vendeur": vendeur,
                "mode_paiement": mode_p,
                "statut": statut,
                "articles": items,
                "remise": s.get("remise", 0),
                "total": s.get("total", 0.0),
                "benefice_total": s.get("benefice_total", 0.0)
            }

            # Conteneur des actions d'icônes
            actions_w = QWidget()
            act_layout = QHBoxLayout(actions_w)
            act_layout.setContentsMargins(4, 2, 4, 2)
            act_layout.setSpacing(6)
            act_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

            btn_view = QPushButton("👁")
            btn_view.setToolTip("Voir les détails")
            btn_view.setProperty("class", "TableActionBtn")
            btn_view.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_view.clicked.connect(lambda _, data=sale_normalized: self.show_details(data))

            btn_print = QPushButton("🖨")
            btn_print.setToolTip("Imprimer la facture")
            btn_print.setProperty("class", "TableActionBtn")
            btn_print.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_print.clicked.connect(lambda _, vid=id_vente: self.print_invoice(vid))

            btn_cancel = QPushButton("✖")
            btn_cancel.setToolTip("Annuler la vente")
            btn_cancel.setProperty("class", "TableActionBtnDanger")
            btn_cancel.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_cancel.clicked.connect(lambda _, vid=id_vente: self.cancel_sale(vid))

            act_layout.addWidget(btn_view)
            act_layout.addWidget(btn_print)
            act_layout.addWidget(btn_cancel)

            self.ui.table_sales.setCellWidget(row, 10, actions_w)

    def show_details(self, sale_data):
        dlg = SaleDetailDialog(sale_data, self.ui)
        dlg.exec()

    def print_invoice(self, sale_id):
        QMessageBox.information(self.ui, "Impression", f"Impression de la facture {sale_id} lancée...")

    def cancel_sale(self, sale_id):
        reply = QMessageBox.question(
            self.ui, "Confirmation",
            f"Voulez-vous vraiment annuler la vente {sale_id} ? Cette action recréditera le stock.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            sales = self.load_all_sales()
            sale_to_cancel = None
            for s in sales:
                if str(s.get("id_vente")) == str(sale_id):
                    sale_to_cancel = s
                    break
            
            if sale_to_cancel:
                DataExporter.restaurer_stock_vente_annulee(sale_to_cancel, parent_widget=self.ui)
                
                # Marquer la vente comme annulée
                sale_to_cancel["statut"] = "Annulée"
                self.save_all_sales(sales)
                QMessageBox.information(self.ui, "Succès", f"La vente {sale_id} a été annulée et le stock a été restauré.")
                self.load_and_refresh_all()

    def export_data(self):
        filtered_sales = self.get_filtered_sales()
        
        if not filtered_sales:
            QMessageBox.warning(
                self.ui,
                "Aucune donnée",
                "Il n'y a aucune vente filtrée à exporter."
            )
            return

        success = DataExporter.export_sales_data(filtered_sales, parent_widget=self.ui)
        
        if success:
            QMessageBox.information(
                self.ui,
                "Exportation réussie",
                "Le fichier a été généré avec succès."
            )