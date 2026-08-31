import os
from datetime import datetime
from PySide6.QtWidgets import QFileDialog, QMessageBox, QWidget

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import json


class DataExporter:
    """ Service d'exportation de l'historique des ventes au format Excel (.xlsx) stylisé """

    @staticmethod
    def export_sales_data(sales_data: list, parent_widget: QWidget = None) -> bool:
        if not sales_data:
            QMessageBox.warning(
                parent_widget,
                "Exportation impossible",
                "Aucune donnée filtrée disponible à exporter."
            )
            return False

        default_filename = f"Rapport_Ventes_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        file_path, _ = QFileDialog.getSaveFileName(
            parent_widget,
            "Exporter en Excel stylisé",
            default_filename,
            "Fichier Excel (*.xlsx)"
        )

        if not file_path:
            return False

        if not file_path.endswith(".xlsx"):
            file_path += ".xlsx"

        try:
            return DataExporter._generate_styled_excel(sales_data, file_path)
        except Exception as e:
            QMessageBox.critical(
                parent_widget,
                "Erreur d'exportation",
                f"Une erreur s'est produite lors de l'exportation Excel :\n{str(e)}"
            )
            return False

    @staticmethod
    def _extract_unit_price(item: dict) -> float:
        """ Extrait le prix unitaire d'un article en priorisant la clé prix_vente """
        for key in ("prix_vente", "prix_unitaire", "prix", "pu", "unit_price", "price"):
            if key in item and item[key] is not None:
                try:
                    val = float(item[key])
                    if val >= 0:
                        return val
                except (ValueError, TypeError):
                    continue

        for sub_key in ("article", "produit"):
            if sub_key in item and isinstance(item[sub_key], dict):
                sub_dict = item[sub_key]
                for key in ("prix_vente", "prix_unitaire", "prix", "pu"):
                    if key in sub_dict and sub_dict[key] is not None:
                        try:
                            return float(sub_dict[key])
                        except (ValueError, TypeError):
                            continue

        return 0.0

    @staticmethod
    def _get_sales_period_string(sales_data: list) -> str:
        """ Détermine la plage de dates couverte par les ventes de la liste """
        parsed_dates = []
        
        for s in sales_data:
            d_raw = s.get("date") or s.get("created_at") or s.get("date_vente")
            if not d_raw:
                continue
            
            if isinstance(d_raw, datetime):
                parsed_dates.append(d_raw)
            elif isinstance(d_raw, str):
                # Tente de parser plusieurs formats de date courants
                for fmt in (
                    "%Y-%m-%d %H:%M:%S", "%d/%m/%Y %H:%M:%S", 
                    "%Y-%m-%d %H:%M", "%d/%m/%Y %H:%M",
                    "%Y-%m-%d", "%d/%m/%Y"
                ):
                    try:
                        parsed_dates.append(datetime.strptime(d_raw.split('.')[0], fmt))
                        break
                    except ValueError:
                        continue

        if not parsed_dates:
            return "Période : Non spécifiée"

        min_date = min(parsed_dates).strftime("%d/%m/%Y")
        max_date = max(parsed_dates).strftime("%d/%m/%Y")

        if min_date == max_date:
            return f"Période du rapport : {min_date}"
        else:
            return f"Période du rapport : du {min_date} au {max_date}"

    @staticmethod
    def _get_boutique_path() -> str:
        """
        Récupère le chemin du fichier Excel de la boutique depuis chemin.json
        
        Returns:
            str: Chemin du fichier Excel ou None si introuvable
        """
        # Chercher chemin.json dans plusieurs emplacements possibles
        possible_paths = [
            os.path.join(os.getcwd(), "chemin.json"),
            os.path.join(os.getcwd(), "data", "chemin.json"),
            os.path.join(os.path.dirname(os.getcwd()), "chemin.json"),
            os.path.join(os.path.dirname(os.path.dirname(os.getcwd())), "chemin.json"),
        ]
        
        chemin_json_path = None
        for path in possible_paths:
            if os.path.exists(path):
                chemin_json_path = path
                break
        
        if not chemin_json_path:
            # Essayer de chercher dans les sous-dossiers
            for root, dirs, files in os.walk(os.getcwd()):
                if "chemin.json" in files:
                    chemin_json_path = os.path.join(root, "chemin.json")
                    break
        
        if not chemin_json_path:
            print(" Fichier chemin.json introuvable")
            return None
        
        try:
            with open(chemin_json_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                
            chemin_acces = data.get("chemin_acces")
            existe = data.get("existe", False)
            est_fichier = data.get("est_fichier", False)
            
            if chemin_acces and existe and est_fichier:
                # Vérifier que le fichier existe réellement
                if os.path.exists(chemin_acces):
                    print(f" Chemin boutique trouvé : {chemin_acces}")
                    return chemin_acces
                else:
                    print(f" Le fichier n'existe plus : {chemin_acces}")
                    return None
            else:
                print(f" Chemin invalide dans chemin.json : {data}")
                return None
                
        except json.JSONDecodeError as e:
            print(f" Erreur de lecture JSON : {e}")
            return None
        except Exception as e:
            print(f"Erreur lors de la lecture de chemin.json : {e}")
            return None

    @staticmethod
    def restaurer_stock_vente_annulee(sale_data: dict, parent_widget: QWidget = None) -> bool:
        """
        Remet dans le stock de la boutique les articles d'une vente annulée.
        
        Args:
            sale_data: Dictionnaire contenant les informations de la vente annulée
            parent_widget: Widget parent pour les messages d'erreur
            
        Returns:
            bool: True si la restauration a réussi, False sinon
        """
        try:
            # Récupérer le chemin du fichier Excel de la boutique depuis chemin.json
            boutique_path = DataExporter._get_boutique_path()
            
            if not boutique_path:
                QMessageBox.warning(
                    parent_widget,
                    "Fichier introuvable",
                    "Le fichier de la boutique n'a pas été trouvé.\n"
                    "Vérifiez que le fichier chemin.json existe et contient un chemin valide."
                )
                return False

            # Charger le fichier Excel
            workbook = openpyxl.load_workbook(boutique_path)
            sheet = workbook.active

            # Trouver les colonnes pertinentes
            headers = {}
            for col_idx, cell in enumerate(sheet[1], 1):
                if cell.value:
                    headers[str(cell.value).strip().lower()] = col_idx

            # Vérifier les colonnes nécessaires
            col_nom = headers.get("nom") or headers.get("nom_produit") or headers.get("produit") or headers.get("designation")
            col_quantite = headers.get("quantite") or headers.get("quantité") or headers.get("stock") or headers.get("qte")
            
            if not col_nom or not col_quantite:
                QMessageBox.warning(
                    parent_widget,
                    "Colonnes introuvables",
                    f"Impossible de trouver les colonnes 'Nom' et 'Quantite' dans le fichier Excel.\n"
                    f"Colonnes trouvées : {list(headers.keys())}"
                )
                workbook.close()
                return False

            # Récupérer les articles de la vente
            articles = sale_data.get("articles") or sale_data.get("items", [])
            
            if not articles:
                QMessageBox.warning(
                    parent_widget,
                    "Aucun article",
                    "Cette vente ne contient aucun article à restaurer."
                )
                workbook.close()
                return False

            # Dictionnaire pour suivre les quantités à restaurer
            quantites_a_restaurer = {}
            for article in articles:
                nom = article.get("nom", "")
                quantite = article.get("quantite", 0)
                if nom and quantite > 0:
                    quantites_a_restaurer[nom] = quantites_a_restaurer.get(nom, 0) + quantite

            print(f"Articles à restaurer : {quantites_a_restaurer}")

            # Parcourir les lignes du fichier Excel et restaurer les quantités
            articles_restaures = 0
            articles_non_trouves = []

            for row_idx in range(2, sheet.max_row + 1):
                nom_produit = sheet.cell(row=row_idx, column=col_nom).value
                if nom_produit:
                    nom_produit_str = str(nom_produit).strip()
                    if nom_produit_str in quantites_a_restaurer:
                        quantite_a_ajouter = quantites_a_restaurer[nom_produit_str]
                        
                        quantite_actuelle = sheet.cell(row=row_idx, column=col_quantite).value
                        try:
                            quantite_actuelle = int(float(quantite_actuelle)) if quantite_actuelle else 0
                        except (ValueError, TypeError):
                            quantite_actuelle = 0

                        # Ajouter la quantité
                        nouvelle_quantite = quantite_actuelle + quantite_a_ajouter
                        sheet.cell(row=row_idx, column=col_quantite, value=nouvelle_quantite)
                        
                        articles_restaures += 1
                        print(f" Restauré : {nom_produit_str} ({quantite_actuelle} + {quantite_a_ajouter} = {nouvelle_quantite})")

            # Vérifier les articles non trouvés
            for nom, quantite in quantites_a_restaurer.items():
                trouve = False
                for row_idx in range(2, sheet.max_row + 1):
                    nom_produit = sheet.cell(row=row_idx, column=col_nom).value
                    if nom_produit and str(nom_produit).strip() == nom:
                        trouve = True
                        break
                if not trouve:
                    articles_non_trouves.append(f"{nom} (x{quantite})")

            # Sauvegarder le fichier
            workbook.save(boutique_path)
            workbook.close()

            # Message de résultat
            if articles_restaures > 0:
                message = f" {articles_restaures} article(s) restauré(s) dans le stock."
                if articles_non_trouves:
                    message += "\n\n Articles non trouvés dans la boutique :\n" + "\n".join(articles_non_trouves)
                QMessageBox.information(parent_widget, "Restauration réussie", message)
                return True
            else:
                if articles_non_trouves:
                    QMessageBox.warning(
                        parent_widget,
                        "Aucun article restauré",
                        "Aucun article de cette vente n'a pu être restauré.\n\n"
                        "Articles non trouvés :\n" + "\n".join(articles_non_trouves)
                    )
                else:
                    QMessageBox.warning(
                        parent_widget,
                        "Aucun article restauré",
                        "Aucun article de cette vente n'a pu être restauré dans le stock."
                    )
                return False

        except PermissionError:
            QMessageBox.critical(
                parent_widget,
                "Erreur de permission",
                "Le fichier Excel est peut-être ouvert dans une autre application.\n"
                "Fermez-le puis réessayez."
            )
            return False
        except Exception as e:
            QMessageBox.critical(
                parent_widget,
                "Erreur de restauration",
                f"Une erreur s'est produite lors de la restauration du stock :\n{str(e)}"
            )
            return False

    @staticmethod
    def _generate_styled_excel(sales_data: list, file_path: str) -> bool:
        wb = openpyxl.Workbook()
        
        # --- STYLES ---
        HEADER_FILL = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
        HEADER_FONT = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
        
        TITLE_FONT = Font(name="Segoe UI", size=16, bold=True, color="1E293B")
        SUBTITLE_FONT = Font(name="Segoe UI", size=9, italic=True, color="64748B")
        PERIOD_FONT = Font(name="Segoe UI", size=10, bold=True, color="2563EB")
        
        ZEBRA_FILL = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")
        WHITE_FILL = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")
        
        CARD_TITLE_FONT = Font(name="Segoe UI", size=9, bold=True, color="475569")
        CARD_VALUE_FONT = Font(name="Segoe UI", size=14, bold=True, color="0F172A")
        CARD_FILL = PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid")
        
        TOTAL_FILL = PatternFill(start_color="E2E8F0", end_color="E2E8F0", fill_type="solid")
        TOTAL_FONT = Font(name="Segoe UI", size=11, bold=True, color="0F172A")

        THIN_BORDER = Border(
            left=Side(style='thin', color='CBD5E1'),
            right=Side(style='thin', color='CBD5E1'),
            top=Side(style='thin', color='CBD5E1'),
            bottom=Side(style='thin', color='CBD5E1')
        )
        CARD_BORDER = Border(
            left=Side(style='thin', color='CBD5E1'),
            right=Side(style='thin', color='CBD5E1'),
            top=Side(style='thin', color='CBD5E1'),
            bottom=Side(style='thin', color='CBD5E1')
        )

        CURRENCY_FORMAT = '#,##0 "FCFA"'
        INTEGER_FORMAT = '#,##0'

        # SYNTHESE SUR LES VENTES
        ws = wb.active
        ws.title = "Synthèse des Ventes"
        ws.views.sheetView[0].showGridLines = True

        # En-tête et période du rapport
        period_str = DataExporter._get_sales_period_string(sales_data)

        ws["A1"] = "RAPPORT D'HISTORIQUE DES VENTES"
        ws["A1"].font = TITLE_FONT
        
        ws["A2"] = period_str
        ws["A2"].font = PERIOD_FONT

        ws["A3"] = f"Généré le : {datetime.now().strftime('%d/%m/%Y à %H:%M:%S')}"
        ws["A3"].font = SUBTITLE_FONT

        # Métriques KPIs
        payees = [s for s in sales_data if s.get("statut", "Payée") == "Payée"]
        ca_total = sum(s.get("total", 0.0) for s in payees)
        benefice_total = sum(s.get("benefice_total", 0.0) for s in payees)
        nb_ventes = len(sales_data)

        kpis = [
            ("TOTAL TRANSACTIONS", nb_ventes, INTEGER_FORMAT, "B", "C"),
            ("CHIFFRE D'AFFAIRES", ca_total, CURRENCY_FORMAT, "E", "F"),
            ("BÉNÉFICE NET", benefice_total, CURRENCY_FORMAT, "H", "I")
        ]

        for title, val, fmt, col1, col2 in kpis:
            ws.merge_cells(f"{col1}5:{col2}5")
            ws.merge_cells(f"{col1}6:{col2}6")
            
            cell_title = ws[f"{col1}5"]
            cell_title.value = title
            cell_title.font = CARD_TITLE_FONT
            cell_title.alignment = Alignment(horizontal="center", vertical="center")
            
            cell_val = ws[f"{col1}6"]
            cell_val.value = val
            cell_val.font = CARD_VALUE_FONT
            cell_val.number_format = fmt
            cell_val.alignment = Alignment(horizontal="center", vertical="center")

            for r in range(5, 7):
                for col_letter in [col1, col2]:
                    cell = ws[f"{col_letter}{r}"]
                    cell.fill = CARD_FILL
                    cell.border = CARD_BORDER

        headers = [
            "ID Vente", "Date & Heure", "Client", "Vendeur",
            "Paiement", "Statut", "Article / Produit", "Prix Unitaire", "Quantité", "Total Payé", "Bénéfice"
        ]

        start_row = 8
        for col_idx, h in enumerate(headers, 1):
            cell = ws.cell(row=start_row, column=col_idx, value=h)
            cell.font = HEADER_FONT
            cell.fill = HEADER_FILL
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = THIN_BORDER

        current_row = start_row + 1

        for sale_idx, s in enumerate(sales_data):
            items = s.get("articles") or s.get("items", [])
            if not items:
                items = [{"nom": "Aucun produit", "quantite": 0}]

            nb_items = len(items)
            sale_start_row = current_row
            sale_end_row = current_row + nb_items - 1
            current_fill = ZEBRA_FILL if (sale_idx % 2 == 0) else WHITE_FILL

            vendeur = s.get("vendeur")
            v_str = vendeur.get("fullname") if isinstance(vendeur, dict) else str(vendeur or "Inconnu")

            # Extraction des informations client
            client_data = s.get("client", "Client Anonyme")
            if isinstance(client_data, dict):
                client_parts = []
                if client_data.get("nom"):
                    client_parts.append(client_data["nom"])
                if client_data.get("telephone"):
                    client_parts.append(f"{client_data['telephone']}")
                if client_data.get("localisation"):
                    client_parts.append(f" {client_data['localisation']}")
                client_str = " | ".join(client_parts) if client_parts else "Client Anonyme"
            else:
                client_str = str(client_data) if client_data else "Client Anonyme"

            for idx, item in enumerate(items):
                r = sale_start_row + idx
                
                pu = DataExporter._extract_unit_price(item)
                qte = item.get("quantite") if item.get("quantite") is not None else item.get("qte", 1)

                nom_article = (
                    item.get("nom") or 
                    item.get("designation") or 
                    (item.get("article", {}).get("nom") if isinstance(item.get("article"), dict) else None) or
                    "Produit"
                )

                # Article / Produit (Col 7)
                c_nom = ws.cell(row=r, column=7, value=nom_article)
                c_nom.alignment = Alignment(horizontal="left", vertical="center")
                
                # Prix Unitaire (Col 8)
                c_pu = ws.cell(row=r, column=8, value=pu)
                c_pu.number_format = CURRENCY_FORMAT
                c_pu.alignment = Alignment(horizontal="right", vertical="center")

                # Quantité (Col 9)
                c_qte = ws.cell(row=r, column=9, value=qte)
                c_qte.number_format = INTEGER_FORMAT
                c_qte.alignment = Alignment(horizontal="center", vertical="center")

                for c_idx in range(1, 12):
                    cell = ws.cell(row=r, column=c_idx)
                    cell.font = Font(name="Segoe UI", size=10)
                    cell.fill = current_fill
                    cell.border = THIN_BORDER

            # 2. Informations de la vente
            ws.cell(row=sale_start_row, column=1, value=s.get("id_vente", "N/A"))
            ws.cell(row=sale_start_row, column=2, value=s.get("date", ""))
            ws.cell(row=sale_start_row, column=3, value=client_str)
            ws.cell(row=sale_start_row, column=4, value=v_str)
            ws.cell(row=sale_start_row, column=5, value=s.get("mode_paiement") or s.get("paiement", "Espèces"))
            ws.cell(row=sale_start_row, column=6, value=s.get("statut", "Payée"))
            
            c_tot = ws.cell(row=sale_start_row, column=10, value=s.get("total", 0.0))
            c_tot.number_format = CURRENCY_FORMAT

            c_ben = ws.cell(row=sale_start_row, column=11, value=s.get("benefice_total", 0.0))
            c_ben.number_format = CURRENCY_FORMAT

            # 3. Fusion si multi-produits
            if nb_items > 1:
                columns_to_merge = [1, 2, 3, 4, 5, 6, 10, 11]
                for col_c in columns_to_merge:
                    ws.merge_cells(start_row=sale_start_row, start_column=col_c, end_row=sale_end_row, end_column=col_c)
                    
                    merged_cell = ws.cell(row=sale_start_row, column=col_c)
                    if col_c in (1, 2, 5, 6):
                        merged_cell.alignment = Alignment(horizontal="center", vertical="center")
                    elif col_c in (3, 4):
                        merged_cell.alignment = Alignment(horizontal="left", vertical="center")
                    elif col_c in (10, 11):
                        merged_cell.alignment = Alignment(horizontal="right", vertical="center")
            else:
                ws.cell(row=sale_start_row, column=1).alignment = Alignment(horizontal="center", vertical="center")
                ws.cell(row=sale_start_row, column=2).alignment = Alignment(horizontal="center", vertical="center")
                ws.cell(row=sale_start_row, column=3).alignment = Alignment(horizontal="left", vertical="center")
                ws.cell(row=sale_start_row, column=4).alignment = Alignment(horizontal="left", vertical="center")
                ws.cell(row=sale_start_row, column=5).alignment = Alignment(horizontal="center", vertical="center")
                ws.cell(row=sale_start_row, column=6).alignment = Alignment(horizontal="center", vertical="center")
                ws.cell(row=sale_start_row, column=10).alignment = Alignment(horizontal="right", vertical="center")
                ws.cell(row=sale_start_row, column=11).alignment = Alignment(horizontal="right", vertical="center")

            current_row = sale_end_row + 1

        # Ligne de Totalisation Générale
        ws.cell(row=current_row, column=1, value="TOTAL GENERAL").font = TOTAL_FONT
        ws.cell(row=current_row, column=1).alignment = Alignment(horizontal="left", vertical="center")
        
        ws.cell(row=current_row, column=9, value=f"=SUM(I9:I{current_row-1})").number_format = INTEGER_FORMAT
        ws.cell(row=current_row, column=10, value=f"=SUM(J9:J{current_row-1})").number_format = CURRENCY_FORMAT
        ws.cell(row=current_row, column=11, value=f"=SUM(K9:K{current_row-1})").number_format = CURRENCY_FORMAT

        for col_idx in range(1, len(headers) + 1):
            c = ws.cell(row=current_row, column=col_idx)
            c.fill = TOTAL_FILL
            c.font = TOTAL_FONT
            c.border = THIN_BORDER
            if col_idx in (9, 10, 11):
                c.alignment = Alignment(horizontal="right" if col_idx != 9 else "center", vertical="center")

        # FEUILLE 2 : DETAIL ARTICLES VENDUS
        ws_items = wb.create_sheet(title="Détail des Articles")
        ws_items.views.sheetView[0].showGridLines = True

        item_headers = ["ID Vente", "Date", "Article / Produit", "Prix Unitaire", "Quantité", "Total Payé"]
        for col_idx, h in enumerate(item_headers, 1):
            cell = ws_items.cell(row=1, column=col_idx, value=h)
            cell.font = HEADER_FONT
            cell.fill = HEADER_FILL
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = THIN_BORDER

        item_row = 2
        for s in sales_data:
            v_id = s.get("id_vente", "N/A")
            v_date = s.get("date", "")
            items = s.get("articles") or s.get("items", [])

            for item in items:
                pu = DataExporter._extract_unit_price(item)
                qte = item.get("quantite") if item.get("quantite") is not None else item.get("qte", 1)
                st = item.get("total", pu * qte)

                nom_article = (
                    item.get("nom") or 
                    item.get("designation") or 
                    (item.get("article", {}).get("nom") if isinstance(item.get("article"), dict) else None) or
                    "Produit"
                )

                ws_items.cell(row=item_row, column=1, value=v_id).alignment = Alignment(horizontal="center")
                ws_items.cell(row=item_row, column=2, value=v_date).alignment = Alignment(horizontal="center")
                ws_items.cell(row=item_row, column=3, value=nom_article)
                
                c_pu = ws_items.cell(row=item_row, column=4, value=pu)
                c_pu.number_format = CURRENCY_FORMAT
                c_pu.alignment = Alignment(horizontal="right")

                c_qte = ws_items.cell(row=item_row, column=5, value=qte)
                c_qte.number_format = INTEGER_FORMAT
                c_qte.alignment = Alignment(horizontal="center")

                c_st = ws_items.cell(row=item_row, column=6, value=st)
                c_st.number_format = CURRENCY_FORMAT
                c_st.alignment = Alignment(horizontal="right")

                for col_idx in range(1, 7):
                    c = ws_items.cell(row=item_row, column=col_idx)
                    c.font = Font(name="Segoe UI", size=10)
                    c.border = THIN_BORDER
                    if item_row % 2 == 0:
                        c.fill = ZEBRA_FILL

                item_row += 1

        # Ajustement des colonnes
        for sheet in [ws, ws_items]:
            for col in sheet.columns:
                max_len = 0
                col_letter = get_column_letter(col[0].column)
                for cell in col:
                    if cell.row in (1, 2, 3, 5, 6) and sheet == ws:
                        continue
                    if cell.value is not None:
                        max_len = max(max_len, len(str(cell.value)))
                sheet.column_dimensions[col_letter].width = max(max_len + 4, 12)

        wb.save(file_path)
        return True