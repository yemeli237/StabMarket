import json
import os
from pathlib import Path
import pandas as pd
from PySide6.QtWidgets import QFileDialog, QMessageBox, QWidget
import time
from datetime import datetime
import openpyxl


def setup_chemin_magasin(json_filename="chemin_magazin.json", parent_widget: QWidget = None):
    safe_parent = parent_widget if isinstance(parent_widget, QWidget) else None

    # Remonte d'un niveau (de APP/test/ vers APP/View/)
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    json_path = os.path.join(base_dir, "View", json_filename)

    excel_path = None

    # Lecture du fichier JSON s'il existe
    if os.path.exists(json_path):
        try:
            with open(json_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                excel_path = data.get("chemin_acces")
        except Exception:
            excel_path = None

    if not excel_path or not os.path.exists(excel_path):
        reply = QMessageBox.question(
            safe_parent,
            "Erreur de chargement des données",
            "Aucun fichier de magasin n'est configuré.\nVoulez-vous importer les données des produits du magasin ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.Yes
        )

        if reply == QMessageBox.StandardButton.Yes:
            excel_path, _ = QFileDialog.getOpenFileName(
                safe_parent,
                "Sélectionner le fichier Excel des produits du magasin",
                "",
                "Fichiers Excel (*.xlsx *.xls)"
            )

        if not excel_path:
            # 2. Définition du chemin exact dans Documents/Stab Market/Data
            data_dir = Path.home() / "Documents" / "Stab Market" / "Data"
            data_dir.mkdir(parents=True, exist_ok=True) 

            # stem_name = Path(json_filename).stem
            stem_name = "donnee_magazin"
            default_excel = data_dir / f"{stem_name}.xlsx"

            # 3. Création du fichier Excel vierge s'il n'existe pas encore sur le disque
            if not default_excel.exists():
                df_empty = pd.DataFrame(columns=[
                    "Id", "Numero", "Nom", "categorie", "Prix", "Prix_v", 
                    "Prix_reduc", "Quantite", "Date", "description"
                ])
                df_empty.to_excel(default_excel, index=False)

            excel_path = str(default_excel) 

    # Normalisation et sauvegarde des informations réelles dans le fichier JSON
    normalized_path = os.path.normpath(excel_path)
    filename = os.path.basename(normalized_path)
    _, extension = os.path.splitext(filename)

    structure_data = {
        "chemin_acces": normalized_path,
        "existe": os.path.exists(normalized_path),
        "est_fichier": os.path.isfile(normalized_path),
        "est_dossier": os.path.isdir(normalized_path),
        "nom": filename,
        "extension": extension
    }

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(structure_data, f, indent=4, ensure_ascii=False)

    return structure_data

# Modiffication d'un produit
def modifier_produit_excel(updated_product, json_filename="chemin_magazin.json"):
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    json_path = os.path.join(base_dir, "View", json_filename)

    if not os.path.exists(json_path):
        print(f"[ERROR] Le fichier {json_path} est introuvable.")
        return False

    try:
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            excel_path = data.get("chemin_acces")

        if not excel_path or not os.path.exists(excel_path):
            print(f"[ERROR] Le fichier Excel spécifié est introuvable : {excel_path}")
            return False

        df = pd.read_excel(excel_path)
        ref_target = str(updated_product.get("identifiant", updated_product.get("ref", "")))

        # Recherche de la ligne correspondant à l'identifiant
        mask = df["Id"].astype(str) == ref_target

        if not mask.any():
            print(f"[WARNING] Produit avec ID {ref_target} non trouvé dans le fichier Excel.")
            return False

        df.loc[mask, "Nom"] = updated_product.get("nom")
        df.loc[mask, "categorie"] = updated_product.get("categorie")
        df.loc[mask, "Prix"] = updated_product.get("prix_achat")
        df.loc[mask, "Prix_v"] = updated_product.get("prix_vente", updated_product.get("prix"))
        df.loc[mask, "Prix_reduc"] = updated_product.get("prix_reduction", updated_product.get("prix_reduc"))
        df.loc[mask, "Quantite"] = updated_product.get("stock")
        df.loc[mask, "description"] = updated_product.get("description")

        df.to_excel(excel_path, index=False)
        print(f"[SUCCESS] Produit {ref_target} mis à jour avec succès dans Excel.")
        return True

    except Exception as e:
        print(f"[ERROR] Échec lors de la modification de l'Excel : {e}")
        return False


# Transferer les produits du magazin vers la boutique 
def transferer_produit_magasin_vers_boutique(product_id: str, quantite: int):

    if quantite <= 0:
        return False, "La quantité doit être supérieure à 0."

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    json_magasin_path = os.path.join(base_dir, "View", "chemin_magazin.json")
    json_boutique_path = os.path.join(base_dir, "View", "chemin.json")

    # 1Vérification des fichiers JSON
    if not os.path.exists(json_magasin_path) or not os.path.exists(json_boutique_path):
        return False, "Un des fichiers de configuration JSON est introuvable."

    try:
        with open(json_magasin_path, "r", encoding="utf-8") as f_mag:
            excel_magasin_path = json.load(f_mag).get("chemin_acces")

        with open(json_boutique_path, "r", encoding="utf-8") as f_bou:
            excel_boutique_path = json.load(f_bou).get("chemin_acces")

        if not excel_magasin_path or not os.path.exists(excel_magasin_path):
            return False, "Fichier Excel du Magasin introuvable."

        if not excel_boutique_path or not os.path.exists(excel_boutique_path):
            return False, "Fichier Excel de la Boutique introuvable."

        # 2. Lecture des fichiers Excel
        df_magasin = pd.read_excel(excel_magasin_path)
        df_boutique = pd.read_excel(excel_boutique_path)

        # Recherche du produit source dans le Magasin
        mask_magasin = df_magasin["Id"].astype(str) == str(product_id)

        if not mask_magasin.any():
            return False, f"Produit avec l'ID '{product_id}' non trouvé au Magasin."

        row_magasin = df_magasin.loc[mask_magasin].iloc[0]
        stock_actuel_magasin = int(row_magasin.get("Quantite", 0))

        if stock_actuel_magasin < quantite:
            return False, f"Stock insuffisant au Magasin ({stock_actuel_magasin} disponible(s))."

        # 3. Diminuer le stock dans le Magasin
        df_magasin.loc[mask_magasin, "Quantite"] = stock_actuel_magasin - quantite

        # 4. Traitement et synchronisation dans la Boutique
        mask_boutique = df_boutique["Id"].astype(str) == str(product_id)

        if mask_boutique.any():
            # Le produit existe déjà : Récupérer et incrémenter le stock actuel de la boutique
            stock_boutique_actuel = int(df_boutique.loc[mask_boutique, "Quantite"].values[0])
            nouveau_stock_boutique = stock_boutique_actuel + quantite

            for col in df_magasin.columns:
                if col in df_boutique.columns and col != "Quantite":
                    df_boutique.loc[mask_boutique, col] = row_magasin[col]

            df_boutique.loc[mask_boutique, "Quantite"] = nouveau_stock_boutique

        else:
            # Nouveau produit dans la Boutique : Copie intégrale de toutes les colonnes
            nouveau_produit = {}
            for col in df_boutique.columns:
                if col in row_magasin:
                    nouveau_produit[col] = row_magasin[col]
                else:
                    nouveau_produit[col] = None

            # Ajuster les champs clés
            nouveau_produit["Id"] = str(product_id)
            nouveau_produit["Quantite"] = quantite

            # Ajout au DataFrame de la boutique
            df_boutique = pd.concat([df_boutique, pd.DataFrame([nouveau_produit])], ignore_index=True)

        # 5. Enregistrement des fichiers Excel
        with pd.ExcelWriter(excel_magasin_path, engine="openpyxl") as writer_mag:
            df_magasin.to_excel(writer_mag, index=False)

        with pd.ExcelWriter(excel_boutique_path, engine="openpyxl") as writer_bou:
            df_boutique.to_excel(writer_bou, index=False)

        print(f"[SUCCESS] Transfert et mise à jour complets pour l'ID {product_id}.")
        return True, "Produit transféré et métadonnées synchronisées avec succès !"

    except Exception as e:
        print(f"[ERROR] Échec lors du transfert : {e}")
        return False, f"Erreur lors du transfert : {str(e)}"


# AJouter un produit dans le magazin
def ajouter_produit_magasin_excel(nouveau_produit: dict, json_filename="chemin_magazin.json"):
    """
    Ajoute un nouveau produit dans le fichier Excel du Grand Magasin spécifié dans chemin_magazin.json.
    """
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    json_path = os.path.join(base_dir, "View", json_filename)

    if not os.path.exists(json_path):
        return False, f"Fichier de configuration introuvable : {json_path}"

    try:
        with open(json_path, "r", encoding="utf-8") as f:
            excel_path = json.load(f).get("chemin_acces")

        if not excel_path or not os.path.exists(excel_path):
            return False, "Fichier Excel du Magasin introuvable."

        df = pd.read_excel(excel_path)

        # Génération d'un ID s'il n'est pas fourni
        ref_id = nouveau_produit.get("identifiant") or nouveau_produit.get("ref")
        if not ref_id:
            ref_id = f"PROD-{datetime.now().strftime('%Y%m%d')}-{len(df) + 1:03d}"

        # Calcul du numéro suivant si la colonne Numero existe
        numero_val = int(df["Numero"].max()) + 1 if "Numero" in df.columns and not df["Numero"].empty else len(df) + 1

        # Date du jour au format YYYY-MM-DD
        date_jour = nouveau_produit.get("date") or datetime.now().strftime("%Y-%m-%d")

        # Alignment des colonnes avec le schéma Excel
        nouvelle_ligne = {
            "Numero": numero_val,
            "Nom": nouveau_produit.get("nom", ""),
            "categorie": nouveau_produit.get("categorie", "Général"),
            "Prix": nouveau_produit.get("prix_achat", 0),
            "Prix_v": nouveau_produit.get("prix_vente", nouveau_produit.get("prix", 0)),
            "Prix_reduc": nouveau_produit.get("prix_reduction", nouveau_produit.get("prix_reduc", 0)),
            "Quantite": nouveau_produit.get("stock", 0),
            "Id": ref_id,
            "Date": date_jour,
            "description": nouveau_produit.get("description", "")
        }

        # Concaténation et écriture Excel
        df = pd.concat([df, pd.DataFrame([nouvelle_ligne])], ignore_index=True)

        with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
            df.to_excel(writer, index=False)

        print(f"[SUCCESS] Produit '{ref_id}' ajouté au Magasin.")
        return True, f"Produit '{nouvelle_ligne['Nom']}' ajouté avec succès (ID: {ref_id})."

    except Exception as e:
        print(f"[ERROR] Échec lors de l'ajout dans l'Excel : {e}")
        return False, f"Erreur d'écriture Excel : {str(e)}"


# Fonction d'importation des donness du magazin 
def importer_fichier_magasin_excel(file_path: str, confirm_callback=None, json_filename="chemin_magazin.json"):
    """
    Importe un fichier Excel/CSV dans le fichier principal du magasin.
    - Crée le fichier magasin s'il n'existe pas encore via setup_chemin_magasin.
    - Respecte la structure stricte des 11 colonnes.
    - Génère automatiquement l'ID (PROD-YYYYMMDDHHMMSS) si vide ou absent.
    - Génère automatiquement la Date si vide ou absente.
    - Met à jour les produits existants et ajoute les nouveaux.
    """
    if not os.path.exists(file_path):
        return False, f"Le fichier sélectionné est introuvable : {file_path}"

    # 1. Lecture du fichier d'importation
    try:
        if file_path.endswith(('.xlsx', '.xls')):
            df_import = pd.read_excel(file_path)
        elif file_path.endswith('.csv'):
            try:
                df_import = pd.read_csv(file_path, encoding='utf-8')
            except UnicodeDecodeError:
                df_import = pd.read_csv(file_path, encoding='latin1')
        else:
            return False, "Format non supporté. Choisissez un fichier Excel (.xlsx, .xls) ou CSV (.csv)."
    except Exception as e:
        return False, f"Impossible de lire le fichier d'importation : {str(e)}"

    if df_import.empty:
        return False, "Le fichier d'importation est vide."

    # Normalisation des en-têtes
    column_mapping = {col: str(col).strip() for col in df_import.columns}
    df_import.rename(columns=column_mapping, inplace=True)

    # Colonne minimale requise
    if "Nom" not in df_import.columns:
        return False, "Colonne obligatoire manquante dans le fichier : Nom"

    # 2. Gestion et validation de 'Quantite'
    if "Quantite" in df_import.columns:
        try:
            df_import['Quantite'] = pd.to_numeric(df_import['Quantite'], errors='coerce').fillna(0).astype(int)
            if (df_import['Quantite'] < 0).any():
                return False, "Données invalides : Le fichier contient des quantités négatives."
        except Exception:
            return False, "Données invalides : La colonne 'Quantite' doit contenir des nombres entiers valides."

    # 3. Vérification des catégories
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    json_summary_path = os.path.join(base_dir, "categories_summary.json")

    existing_categories = set()
    if os.path.exists(json_summary_path):
        try:
            with open(json_summary_path, "r", encoding="utf-8") as f:
                cat_data = json.load(f)
                existing_categories = {
                    c.get("nom_categorie", "").strip().lower() 
                    for c in cat_data.get("categories", []) if "nom_categorie" in c
                }
        except Exception:
            pass

    col_cat = "categorie" if "categorie" in df_import.columns else ("Categorie" if "Categorie" in df_import.columns else None)
    if col_cat:
        imported_categories = set(df_import[col_cat].dropna().astype(str).str.strip())
        missing_categories = [cat for cat in imported_categories if cat.lower() not in existing_categories and cat != ""]

        if missing_categories:
            if confirm_callback:
                msg_cat = (
                    "Les catégories suivantes n'existent pas encore dans le système :\n- "
                    + "\n- ".join(missing_categories) 
                    + "\n\nVoulez-vous les créer automatiquement ?"
                )
                creer_cat = confirm_callback(msg_cat)
                if creer_cat:
                    import test_logique as test
                    for cat_name in missing_categories:
                        test.ajouter_categorie(cat_name)
            else:
                return False, f"Importation annulée. Catégories introuvables : {', '.join(missing_categories)}"

    # 4. Chargement et initialisation automatique du fichier magasin principal
    json_path = os.path.join(base_dir, "View", json_filename)
    excel_path = None

    if os.path.exists(json_path):
        try:
            with open(json_path, "r", encoding="utf-8") as f:
                excel_path = json.load(f).get("chemin_acces")
        except Exception:
            excel_path = None

    if not excel_path or not os.path.exists(excel_path):
        try:
            config = setup_chemin_magasin(json_filename=json_filename)
            excel_path = config.get("chemin_acces")
        except Exception as e:
            return False, f"Impossible d'initialiser le fichier magasin : {str(e)}"

    if not excel_path or not os.path.exists(excel_path):
        return False, "Fichier Excel principal du Magasin introuvable."

    try:
        try:
            df_magasin = pd.read_excel(excel_path)
        except Exception:
            df_magasin = pd.DataFrame()

        # Structure exacte des 11 colonnes du magasin
        expected_cols = [
            "Id", "Numero", "Nom", "categorie", "Prix", "Prix_v", 
            "Prix_reduc", "Quantite", "Date", "description"
        ]
        
        for col in expected_cols:
            if col not in df_magasin.columns:
                df_magasin[col] = None

        if not df_magasin.empty and 'Id' in df_magasin.columns:
            df_magasin['Id'] = df_magasin['Id'].astype(str).str.strip()

        # 5. Iteration et fusion des données
        nb_ajoutes = 0
        nb_mis_a_jour = 0

        for _, row in df_import.iterrows():
            prod_id = str(row['Id']).strip() if 'Id' in row and pd.notna(row['Id']) and str(row['Id']).strip() not in ["", "nan", "None"] else None
            prod_date = str(row['Date']).strip() if 'Date' in row and pd.notna(row['Date']) and str(row['Date']).strip() not in ["", "nan", "None"] else None

            # Date auto si absente
            if not prod_date:
                prod_date = datetime.now().strftime("%Y-%m-%d")

            # Match existant par l'ID
            mask = (df_magasin['Id'] == prod_id) if prod_id else pd.Series([False] * len(df_magasin))

            if prod_id and mask.any():
                # Mise à jour
                for col in df_import.columns:
                    if col in expected_cols and pd.notna(row[col]):
                        df_magasin.loc[mask, col] = row[col]
                    elif col == "Categorie" and pd.notna(row[col]):
                        df_magasin.loc[mask, "categorie"] = row[col]
                
                df_magasin.loc[mask, 'Date'] = prod_date
                nb_mis_a_jour += 1
            else:
                # ID auto si absent
                if not prod_id:
                    prod_id = f"PROD-{datetime.now().strftime('%Y%m%d%H%M%S')}"
                    time.sleep(0.01)

                nouvelle_ligne = {col: None for col in expected_cols}

                # Copie des données entrantes
                for col in df_import.columns:
                    if col in expected_cols:
                        nouvelle_ligne[col] = row[col]
                    elif col == "Categorie":
                        nouvelle_ligne["categorie"] = row[col]

                # Affectation des champs internes
                nouvelle_ligne['Id'] = prod_id
                nouvelle_ligne['Date'] = prod_date

                max_num = pd.to_numeric(df_magasin["Numero"], errors='coerce').max()
                nouvelle_ligne["Numero"] = int(max_num) + 1 if pd.notna(max_num) else len(df_magasin) + 1

                df_magasin = pd.concat([df_magasin, pd.DataFrame([nouvelle_ligne])], ignore_index=True)
                nb_ajoutes += 1

        # Réorganisation stricte selon les 11 colonnes
        df_magasin = df_magasin[expected_cols]

        # Sauvegarde dans le fichier Excel du magasin
        with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
            df_magasin.to_excel(writer, index=False)

        return True, f"Importation réussie ! ({nb_mis_a_jour} produit(s) mis à jour, {nb_ajoutes} nouveau(x) produit(s) ajouté(s))."

    except Exception as e:
        return False, f"Erreur lors de l'enregistrement des données : {str(e)}"


# Rertirerdu magazin
def retirer_produit_magasin(ref_produit):
    if not ref_produit:
        return False, "Référence du produit non spécifiée."

    ref_str = str(ref_produit).strip().lower()

    base_dir = Path(__file__).resolve().parent.parent
    path_magasin = None
    
    configs = [
        base_dir / "APP" / "View" / "chemin_magazin.json",
        base_dir / "View" / "chemin_magazin.json"
    ]
    for cfg in configs:
        if cfg.exists():
            try:
                import json
                with open(cfg, "r", encoding="utf-8") as f:
                    path_magasin = json.load(f).get("chemin_acces")
                break
            except Exception:
                pass

    if not path_magasin or not Path(path_magasin).exists():
        path_magasin = base_dir / "donnee_magazin.xlsx"

    if not Path(path_magasin).exists():
        return False, f"Fichier magasin introuvable : {path_magasin}"

    try:
        wb = openpyxl.load_workbook(path_magasin)
        ws = wb.active

        headers = [str(cell.value or "").strip().lower() for cell in ws[1]]
        
        # Trouver l'index de la colonne ID / Référence
        ref_col = 1
        for idx, h in enumerate(headers, start=1):
            if h in ["id", "ref", "référence", "reference"]:
                ref_col = idx
                break

        row_to_delete = None
        for row in range(2, ws.max_row + 1):
            val = str(ws.cell(row=row, column=ref_col).value or "").strip().lower()
            if val == ref_str:
                row_to_delete = row
                break

        if row_to_delete is None:
            return False, f"Produit avec la référence '{ref_produit}' introuvable dans le magasin."

        ws.delete_rows(row_to_delete)
        wb.save(path_magasin)
        return True, f"Produit '{ref_produit}' retiré du magasin avec succès."

    except PermissionError:
        return False, "Impossible de sauvegarder : le fichier Excel est actuellement ouvert dans un autre programme."
    except Exception as e:
        return False, f"Erreur lors de la suppression du produit : {e}"