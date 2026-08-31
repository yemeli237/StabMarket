import os
import json
import pandas as pd
from pathlib import Path
import openpyxl


def deduire_stock_boutique(panier, json_filename="chemin.json"):

    if not panier:
        return False, "Le panier est vide."

    # Recherche du fichier de configuration chemin_boutique.json
    base_dir = Path(__file__).resolve().parent.parent
    possible_paths = [
        base_dir / "APP" / "View" / json_filename,
        base_dir / "View" / json_filename,
        Path(json_filename)
    ]

    json_path = None
    for p in possible_paths:
        if p.exists():
            json_path = p
            break

    if not json_path:
        return False, f"Fichier de configuration introuvable : {json_filename}"

    # Récupération du chemin du fichier Excel de la boutique
    try:
        with open(json_path, "r", encoding="utf-8") as f:
            excel_path = json.load(f).get("chemin_acces")

        if not excel_path or not os.path.exists(excel_path):
            return False, "Fichier Excel du stock de la boutique introuvable."
    except Exception as e:
        return False, f"Erreur lors de la lecture du fichier JSON : {str(e)}"

    # Mise à jour des quantités dans le fichier Excel
    try:
        df_boutique = pd.read_excel(excel_path)

        # Identification de la colonne 'Quantite'
        qte_col = None
        for col in df_boutique.columns:
            if str(col).strip().lower() in ["quantite", "quantité"]:
                qte_col = col
                break

        if not qte_col:
            return False, "Colonne 'Quantite' introuvable dans le fichier boutique."

        # Déduction pour chaque article du panier
        for item in panier:
            qte_vendue = int(item.get("quantite", 1))
            item_id = str(item.get("Id") or item.get("id") or "").strip()
            item_nom = str(item.get("nom") or item.get("Nom") or "").strip().lower()

            mask = None

            # 1. Correspondance prioritaire par ID
            if item_id and "Id" in df_boutique.columns:
                mask = df_boutique["Id"].astype(str).str.strip() == item_id

            # 2. Correspondance par Nom si l'ID n'a pas correspondu
            if (mask is None or not mask.any()) and item_nom and "Nom" in df_boutique.columns:
                mask = df_boutique["Nom"].astype(str).str.strip().str.lower() == item_nom

            # Application de la déduction si le produit est trouvé
            if mask is not None and mask.any():
                df_boutique.loc[mask, qte_col] = pd.to_numeric(
                    df_boutique.loc[mask, qte_col], errors="coerce"
                ).fillna(0) - qte_vendue

                # Éviter d'avoir des stocks négatifs
                df_boutique.loc[df_boutique[qte_col] < 0, qte_col] = 0

        # Réécriture dans l'Excel de la boutique
        with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
            df_boutique.to_excel(writer, index=False)

        return True, "Stock boutique mis à jour avec succès."

    except Exception as e:
        return False, f"Erreur lors de la mise à jour du stock : {str(e)}"



# Sauvegarder les modification
def enregistrer_modification_produit(updated_product):
    """
    Lit chemin.json, retrouve le fichier Excel, met à jour la ligne
    correspondant au produit (par sa référence/ID) et sauvegarde.
    """
    # Résolution du chemin vers chemin.json à la racine (APP/View/chemin.json)
    base_dir = Path(__file__).resolve().parent.parent
    chemin_json_path = base_dir / "View" / "chemin.json"
    
    if not chemin_json_path.exists():
        chemin_json_path = Path("chemin.json")

    try:
        with open(chemin_json_path, "r", encoding="utf-8") as f:
            config_chemin = json.load(f)
            excel_path = config_chemin.get("chemin_acces")
    except Exception as e:
        print(f"Erreur lors de la lecture de chemin.json : {e}")
        return False

    if not excel_path or not Path(excel_path).exists():
        print(f"Fichier Excel introuvable : {excel_path}")
        return False

    try:
        wb = openpyxl.load_workbook(excel_path)
        ws = wb.active

        headers = [cell.value for cell in ws[1]]

        # Recherche de la colonne contenant l'ID/Référence
        ref_col_idx = 1
        for idx, h in enumerate(headers, start=1):
            if h and str(h).strip().lower() in ["référence", "ref", "id", "réf"]:
                ref_col_idx = idx
                break

        # Recherche de la ligne du produit à modifier
        row_to_update = None
        for row in range(2, ws.max_row + 1):
            cell_val = str(ws.cell(row=row, column=ref_col_idx).value or "").strip()
            if cell_val == str(updated_product.get("ref", "")).strip():
                row_to_update = row
                break

        if not row_to_update:
            print(f"Produit avec la référence '{updated_product.get('ref')}' introuvable dans le fichier Excel.")
            return False

        # Mapping entre les clés du dictionnaire et les intitulés des colonnes Excel
        col_map = {
            "nom": "nom",
            "catégorie": "categorie",
            "prix vente": "prix_vente",
            "prix": "prix",
            "prix réduit": "prix_reduc",
            "seuil alerte": "seuil_alerte",
            "description": "description",
            "statut": "statut_text"
        }

        # Mise à jour des valeurs dans les cellules Excel correspondantes
        for col_idx, header_name in enumerate(headers, start=1):
            if not header_name:
                continue
            h_str = str(header_name).strip().lower()
            for key_excel, key_dict in col_map.items():
                if key_excel in h_str and key_dict in updated_product:
                    ws.cell(row=row_to_update, column=col_idx, value=updated_product[key_dict])

        wb.save(excel_path)
        print(f"Modifications enregistrées avec succès dans Excel : {excel_path}")
        return True

    except Exception as e:
        print(f"Erreur lors de l'écriture dans le fichier Excel : {e}")
        return False


def _get_excel_paths():
    base_dir = Path(__file__).resolve().parent.parent / "View"
    
    path_boutique = None
    path_magasin = None

    try:
        with open(base_dir / "chemin.json", "r", encoding="utf-8") as f:
            path_boutique = json.load(f).get("chemin_acces")
    except Exception as e:
        print(f"Erreur lecture chemin.json : {e}")

    try:
        with open(base_dir / "chemin_magazin.json", "r", encoding="utf-8") as f:
            path_magasin = json.load(f).get("chemin_acces")
    except Exception as e:
        print(f"Erreur lecture chemin_magazin.json : {e}")

    return path_boutique, path_magasin


def _trouver_index_colonne(headers, alias_possibles, index_defaut):
    for idx, header in enumerate(headers, start=1):
        if header in alias_possibles:
            return idx
    return index_defaut


def renvoyer_au_magasin(ref_produit, quantite_a_renvoyer):
    path_boutique, path_magasin = _get_excel_paths()
    if not path_boutique or not path_magasin:
        return False

    # 1. Lecture et mise à jour de la Boutique (Décrémentation + récupération des infos)
    wb_b = openpyxl.load_workbook(path_boutique)
    ws_b = wb_b.active
    
    headers_b = [str(cell.value or "").strip().lower() for cell in ws_b[1]]
    ref_col_b = _trouver_index_colonne(headers_b, ["id", "référence", "ref"], 9)
    stock_col_b = _trouver_index_colonne(headers_b, ["quantite", "quantité", "stock"], 8)

    produit_info = {}
    row_boutique_trouve = False

    for row in range(2, ws_b.max_row + 1):
        cell_ref = str(ws_b.cell(row=row, column=ref_col_b).value or "").strip()
        if cell_ref == str(ref_produit).strip():
            row_boutique_trouve = True
            
            # Récupération de l'ensemble des données de la ligne pour le magasin au cas où
            for col_idx, h in enumerate(headers_b, start=1):
                produit_info[h] = ws_b.cell(row=row, column=col_idx).value

            # Diminution du stock en boutique
            stock_actuel = int(float(ws_b.cell(row=row, column=stock_col_b).value or 0))
            nouveau_stock = max(0, stock_actuel - quantite_a_renvoyer)
            ws_b.cell(row=row, column=stock_col_b, value=nouveau_stock)
            break

    if not row_boutique_trouve:
        print(f"Produit {ref_produit} introuvable dans la boutique.")
        return False

    # Sauvegarde sécurisée de la boutique
    try:
        wb_b.save(path_boutique)
    except PermissionError:
        print(f"Erreur de permission : Veuillez fermer le fichier {path_boutique} dans Excel.")
        return False

    # 2. Mise à jour ou création du produit dans le Magasin
    wb_m = openpyxl.load_workbook(path_magasin)
    ws_m = wb_m.active
    
    headers_m = [str(cell.value or "").strip().lower() for cell in ws_m[1]]
    ref_col_m = _trouver_index_colonne(headers_m, ["id", "référence", "ref"], 1)
    stock_col_m = _trouver_index_colonne(headers_m, ["quantite", "quantité", "stock"], 8)

    produit_existe_magasin = False

    # Cas A : Le produit existe déjà -> Augmentation de la quantité
    for row in range(2, ws_m.max_row + 1):
        cell_ref = str(ws_m.cell(row=row, column=ref_col_m).value or "").strip()
        if cell_ref == str(ref_produit).strip():
            stock_actuel = int(float(ws_m.cell(row=row, column=stock_col_m).value or 0))
            ws_m.cell(row=row, column=stock_col_m, value=stock_actuel + quantite_a_renvoyer)
            produit_existe_magasin = True
            break

    # Cas B : Le produit n'existe pas dans le magasin -> Création de la ligne
    if not produit_existe_magasin:
        nouvelle_ligne = []
        for h in headers_m:
            if h in ["id", "référence", "ref"]:
                nouvelle_ligne.append(produit_info.get("id") or produit_info.get("référence") or ref_produit)
            elif h in ["quantite", "quantité", "stock"]:
                nouvelle_ligne.append(quantite_a_renvoyer)
            elif h in produit_info:
                nouvelle_ligne.append(produit_info[h])
            else:
                nouvelle_ligne.append("")
        
        ws_m.append(nouvelle_ligne)

    try:
        wb_m.save(path_magasin)
        print(f"Succès : {quantite_a_renvoyer} x {ref_produit} transféré(s) vers le magasin.")
        return True
    except PermissionError:
        print(f"Erreur de permission : Veuillez fermer le fichier {path_magasin} dans Excel.")
        return False


def retirer_produit_boutique(ref_produit, quantite_a_retirer):
    path_boutique, _ = _get_excel_paths()
    if not path_boutique:
        return False

    wb = openpyxl.load_workbook(path_boutique)
    ws = wb.active

    headers = [str(cell.value or "").strip().lower() for cell in ws[1]]
    
    ref_col = _trouver_index_colonne(headers, ["id", "référence", "ref", "réf"], 9)
    stock_col = _trouver_index_colonne(headers, ["quantite", "quantité", "stock"], 8)

    for row in range(2, ws.max_row + 1):
        cell_ref = str(ws.cell(row=row, column=ref_col).value or "").strip()
        if cell_ref == str(ref_produit).strip():
            stock_actuel = int(float(ws.cell(row=row, column=stock_col).value or 0))
            
            if quantite_a_retirer >= stock_actuel:
                ws.delete_rows(row)
            else:
                ws.cell(row=row, column=stock_col, value=stock_actuel - quantite_a_retirer)
            break

    wb.save(path_boutique)
    print(f"Produit {ref_produit} retiré de la boutique (-{quantite_a_retirer})")
    return True