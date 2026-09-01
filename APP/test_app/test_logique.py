import json
import os
import shutil
import sys
from pathlib import Path
from datetime import datetime
import openpyxl

from test_app.test_boutique import _get_excel_paths, _trouver_index_colonne
sys.path.append(str(Path(__file__).resolve().parent.parent))

import pandas as pd
import test_app.test_path as tp
from PySide6.QtWidgets import QFileDialog, QWidget, QMessageBox

def charger_fichier_excel(
    parent: QWidget = None,
    sheet_name: str | int = 0,
    filename: str = "donnees_boutique.xlsx"
) -> pd.DataFrame | None:

    documents_dir = Path.home() / "Documents" / "Stab Market" / "Data"
    documents_dir.mkdir(parents=True, exist_ok=True)

    parent_widget = parent if isinstance(parent, QWidget) else None
    
    target_excel_path = documents_dir / filename
    magasin_excel_path = documents_dir / "donnees_magasin.xlsx"
    
    fichier_path = None
    try:
        fichier_path = tp.lire_chemin()
    except Exception:
        fichier_path = None

    # Structure vide pour les nouveaux fichiers Excel
    colonnes_requises = [
        "Numero", "Nom", "categorie", "Prix", "seuil alerte",
        "Prix_v", "Prix_reduc", "Quantite", "Id", "Date", "description"
    ]
    df_empty = pd.DataFrame(columns=colonnes_requises)

    # 1. Vérification et création du fichier principal (Boutique)
    if not fichier_path or not os.path.exists(str(fichier_path)):
        try:
            with pd.ExcelWriter(target_excel_path, engine="openpyxl") as writer:
                df_empty.to_excel(writer, index=False, sheet_name="Feuille1")
            fichier_path = str(target_excel_path)
            
            # Enregistrement du chemin boutique dans la config JSON
            tp.ecrire_chemin(fichier_path)
        except Exception as e:
            QMessageBox.critical(
                parent_widget, 
                "Erreur de création", 
                f"Impossible de créer le fichier Excel boutique dans {target_excel_path} :\n{e}"
            )
            return None

    # 2. Vérification et création du fichier secondaire (Magasin)
    if not magasin_excel_path.exists():
        try:
            with pd.ExcelWriter(magasin_excel_path, engine="openpyxl") as writer:
                df_empty.to_excel(writer, index=False, sheet_name="Feuille1")
        except Exception as e:
            print(f"Erreur lors de la création de donnees_magasin.xlsx : {e}")

    # Enregistrement systématique du chemin magasin dans le JSON
    try:
        if hasattr(tp, 'ecrire_chemin_magasin'):
            tp.ecrire_chemin_magasin(str(magasin_excel_path))
        elif hasattr(tp, 'ecrire_cle'):
            tp.ecrire_cle("chemin_magasin", str(magasin_excel_path))
    except Exception as e:
        print(f"Impossible de sauvegarder le chemin magasin : {e}")

    # 3. Lecture et retour des données
    try:
        data = pd.read_excel(fichier_path, sheet_name=sheet_name)
        return data

    except Exception as e:
        QMessageBox.critical(
            parent_widget, 
            "Erreur de lecture", 
            f"Impossible de lire le fichier Excel :\n{e}"
        )
        return None

    
# fonction qui permet de generer des factures 

from datetime import datetime

import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors


def generer_facture_pdf(
    produits_vendus: pd.DataFrame,
    chemin_sortie: str,
    client: str = "Client",
    vendeur: str = "Inconnu",
    numero_facture: str = "0001",
    colonne_nom: str = "Nom",
    colonne_prix: str = "Prix",
    colonne_quantite: str = "quantite_vendue",
    dossier_factures: str = "factures",
) -> None:
    """Génère une facture PDF à partir des produits vendus dans un dossier spécifié.

    Args:
        produits_vendus: DataFrame contenant les lignes vendues.
        chemin_sortie: Nom du fichier (ex: "facture.pdf") ou chemin relatif/absolu.
        client: Nom du client pour lequel la facture est établie.
        vendeur: Nom du vendeur/caissier qui valide la vente.
        numero_facture: Numéro/référence de la facture.
        colonne_nom: Nom de la colonne contenant le nom du produit.
        colonne_prix: Nom de la colonne contenant le prix unitaire.
        colonne_quantite: Nom de la colonne contenant la quantité vendue.
        dossier_factures: Dossier cible où la facture sera enregistrée.

    Raises:
        ValueError: si une colonne requise est manquante.
    """
    colonnes_requises = {colonne_nom, colonne_prix, colonne_quantite}
    colonnes_manquantes = colonnes_requises - set(produits_vendus.columns)
    if colonnes_manquantes:
        raise ValueError(f"Colonne(s) manquante(s) : {', '.join(colonnes_manquantes)}")

    # --- Gestion et création du dossier 'factures' ---
    os.makedirs(dossier_factures, exist_ok=True)
    nom_fichier = os.path.basename(chemin_sortie)
    chemin_final = os.path.join(dossier_factures, nom_fichier)

    styles = getSampleStyleSheet()
    elements = []

    #  En-tete 
    elements.append(Paragraph("FACTURE", styles["Title"]))
    elements.append(Spacer(1, 0.5 * cm))
    elements.append(Paragraph(f"Numéro : {numero_facture}", styles["Normal"]))
    elements.append(Paragraph(f"Client : {client}", styles["Normal"]))
    elements.append(Paragraph(f"Vendeur : {vendeur}", styles["Normal"]))
    elements.append(
        Paragraph(f"Date : {datetime.now().strftime('%d/%m/%Y %H:%M')}", styles["Normal"])
    )
    elements.append(Spacer(1, 1 * cm))

    #  Tableau des produits 
    donnees_tableau = [["Produit", "Quantité", "Prix unitaire", "Total"]]
    total_general = 0.0

    for _, produit in produits_vendus.iterrows():
        nom = str(produit[colonne_nom])
        quantite = produit[colonne_quantite]
        prix_unitaire = produit[colonne_prix]
        sous_total = quantite * prix_unitaire
        total_general += sous_total

        donnees_tableau.append([
            nom,
            str(quantite),
            f"{prix_unitaire:,.0f} FCFA",
            f"{sous_total:,.0f} FCFA",
        ])

    donnees_tableau.append(["", "", "TOTAL", f"{total_general:,.0f} FCFA"])

    tableau = Table(donnees_tableau, colWidths=[7 * cm, 3 * cm, 3.5 * cm, 3.5 * cm])
    tableau.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2c3e50")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -2), 0.5, colors.grey),
        ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
        ("LINEABOVE", (0, -1), (-1, -1), 1, colors.black),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))

    elements.append(tableau)

    doc = SimpleDocTemplate(chemin_final, pagesize=A4)
    doc.build(elements)


def _obtenir_produits_magasin():
    """Charge l'ensemble des produits présents dans le fichier Excel du magasin."""
    _, path_magasin = _get_excel_paths()
    produits_magasin = {}

    if not path_magasin or not Path(path_magasin).exists():
        return produits_magasin

    try:
        wb = openpyxl.load_workbook(path_magasin, data_only=True)
        ws = wb.active

        headers = [str(cell.value or "").strip().lower() for cell in ws[1]]
        
        # Identification dynamique des colonnes
        ref_col = _trouver_index_colonne(headers, ["id", "référence", "ref"], 9)
        nom_col = _trouver_index_colonne(headers, ["nom", "designation", "désignation"], 2)
        cat_col = _trouver_index_colonne(headers, ["categorie", "catégorie"], 3)
        stock_col = _trouver_index_colonne(headers, ["quantite", "quantité", "stock"], 8)
        prix_a_col = _trouver_index_colonne(headers, ["prix", "prix_achat"], 4)
        prix_v_col = _trouver_index_colonne(headers, ["prix_v", "prix_vente"], 6)
        seuil_col = _trouver_index_colonne(headers, ["seuil alerte", "seuil_alerte"], 5)
        date_col = _trouver_index_colonne(headers, ["date"], 10)

        for row in range(2, ws.max_row + 1):
            ref = str(ws.cell(row=row, column=ref_col).value or "").strip()
            nom = str(ws.cell(row=row, column=nom_col).value or "").strip()
            
            if ref or nom:
                key = ref if ref else nom
                
                try:
                    qte = int(float(ws.cell(row=row, column=stock_col).value or 0))
                except (ValueError, TypeError):
                    qte = 0

                try:
                    prix_a = float(ws.cell(row=row, column=prix_a_col).value or 0.0)
                except (ValueError, TypeError):
                    prix_a = 0.0

                try:
                    prix_v = float(ws.cell(row=row, column=prix_v_col).value or 0.0)
                except (ValueError, TypeError):
                    prix_v = 0.0

                try:
                    seuil = int(float(ws.cell(row=row, column=seuil_col).value or 5))
                except (ValueError, TypeError):
                    seuil = 5

                cat = str(ws.cell(row=row, column=cat_col).value or "Non classé").strip()

                produits_magasin[key] = {
                    "ref": ref,
                    "nom": nom,
                    "categorie": cat if cat else "Non classé",
                    "stock_magasin": qte,
                    "prix_achat": prix_a,
                    "prix_vente": prix_v,
                    "seuil_alerte": seuil,
                    "date": ws.cell(row=row, column=date_col).value
                }

    except Exception as e:
        print(f"Erreur lors de la lecture des produits du magasin : {e}")

    return produits_magasin


def sauvegarder_categories_json(products_db, filename="categories_summary.json"):
    if products_db is None:
        products_db = []

    categories_dict = {}

    # 1. Charger les catégories existantes pour conserver les catégories vides
    donnees_existantes = charger_categories_json(filename)
    if donnees_existantes and "categories" in donnees_existantes:
        for cat in donnees_existantes["categories"]:
            nom = cat.get("nom_categorie")
            if nom:
                categories_dict[nom] = {
                    "nom_categorie": nom,
                    "total_produits": 0,
                    "total_quantite_stock": 0,
                    "valeur_stock_vente": 0.0,
                    "valeur_stock_achat": 0.0,
                    "nb_produits_alerte": 0,
                    "nb_produits_rupture": 0,
                    "produits": []
                }

    # 2. Récupérer l'intégralité des produits du magasin
    dict_magasin = _obtenir_produits_magasin()
    
    # Dictionnaire temporaire pour fusionner les données boutique et magasin par référence/nom
    produits_combines = {}

    # 3. Traiter d'abord les produits de la Boutique
    for product in products_db:
        if not isinstance(product, dict):
            continue

        ref = str(product.get("ref") or product.get("Ref") or product.get("Id") or product.get("id") or "").strip()
        nom = str(product.get("nom") or product.get("Nom") or "").strip()

        if not nom and not ref:
            continue

        key = ref if ref else nom

        try:
            stock_b = int(float(product.get("stock") or product.get("Quantite") or product.get("quantite") or 0))
        except (ValueError, TypeError):
            stock_b = 0

        try:
            prix_v = float(product.get("prix_vente") or product.get("Prix_v") or product.get("prix_v") or 0.0)
        except (ValueError, TypeError):
            prix_v = 0.0

        try:
            prix_a = float(product.get("prix_achat") or product.get("Prix") or product.get("prix") or 0.0)
        except (ValueError, TypeError):
            prix_a = 0.0

        try:
            seuil = int(float(product.get("seuil_alerte") or product.get("seuil alerte") or 5))
        except (ValueError, TypeError):
            seuil = 5

        cat_nom = str(product.get("categorie") or product.get("Categorie") or product.get("catégorie") or "Non classé").strip()

        produits_combines[key] = {
            "ref": ref,
            "nom": nom,
            "categorie": cat_nom if cat_nom else "Non classé",
            "date": product.get("date") or product.get("Date"),
            "stock_boutique": stock_b,
            "stock_magasin": 0, # Sera complété si trouvé dans le magasin
            "prix_vente": prix_v,
            "prix_achat": prix_a,
            "seuil_alerte": seuil,
            "statut": product.get("statut_text") or product.get("Statut")
        }

    # 4. Fusionner les produits du magasin (met à jour le stock magasin ou ajoute le produit s'il n'existe qu'au magasin)
    for key, item_m in dict_magasin.items():
        if key in produits_combines:
            produits_combines[key]["stock_magasin"] = item_m["stock_magasin"]
        else:
            # Produit présent UNIQUEMENT dans le magasin
            produits_combines[key] = {
                "ref": item_m["ref"],
                "nom": item_m["nom"],
                "categorie": item_m["categorie"],
                "date": item_m["date"],
                "stock_boutique": 0,
                "stock_magasin": item_m["stock_magasin"],
                "prix_vente": item_m["prix_vente"],
                "prix_achat": item_m["prix_achat"],
                "seuil_alerte": item_m["seuil_alerte"],
                "statut": None
            }

    # 5. Organiser tous les produits combinés dans leurs catégories respectives
    for key, p in produits_combines.items():
        cat_nom = p["categorie"]

        if cat_nom not in categories_dict:
            categories_dict[cat_nom] = {
                "nom_categorie": cat_nom,
                "total_produits": 0,
                "total_quantite_stock": 0,
                "valeur_stock_vente": 0.0,
                "valeur_stock_achat": 0.0,
                "nb_produits_alerte": 0,
                "nb_produits_rupture": 0,
                "produits": []
            }

        cat_data = categories_dict[cat_nom]

        stock_boutique = p["stock_boutique"]
        stock_magasin = p["stock_magasin"]
        stock_total = stock_boutique + stock_magasin
        prix_v = p["prix_vente"]
        prix_a = p["prix_achat"]
        seuil = p["seuil_alerte"]

        cat_data["total_produits"] += 1
        cat_data["total_quantite_stock"] += stock_total
        cat_data["valeur_stock_vente"] += stock_total * prix_v
        cat_data["valeur_stock_achat"] += stock_total * prix_a

        if stock_total == 0:
            cat_data["nb_produits_rupture"] += 1
        elif stock_total <= seuil:
            cat_data["nb_produits_alerte"] += 1

        cat_data["produits"].append({
            "ref": p["ref"],
            "nom": p["nom"],
            "date": str(p["date"]) if p["date"] is not None else None,
            "stock_boutique": stock_boutique,
            "stock_magasin": stock_magasin,
            "stock_total": stock_total,
            "prix_vente": prix_v,
            "prix_achat": prix_a,
            "statut": p["statut"]
        })

    # 6. Calcul des moyennes et construction de la réponse
    categories_list = []
    nombre_total_produits_valides = 0

    for cat_nom, data in categories_dict.items():
        total_prods = data["total_produits"]
        nombre_total_produits_valides += total_prods

        data["valeur_stock_vente"] = round(data["valeur_stock_vente"], 2)
        data["valeur_stock_achat"] = round(data["valeur_stock_achat"], 2)

        somme_prix = sum(prod["prix_vente"] for prod in data["produits"])
        data["prix_moyen_vente"] = round(somme_prix / total_prods, 2) if total_prods > 0 else 0.0

        categories_list.append(data)

    export_payload = {
        "metadata": {
            "date_export": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "nombre_total_categories": len(categories_list),
            "nombre_total_produits": nombre_total_produits_valides
        },
        "categories": categories_list
    }

    try:
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(export_payload, f, ensure_ascii=False, indent=4)
        print(f"Sauvegarde des catégories réussie dans : {os.path.abspath(filename)}")
        return True
    except Exception as e:
        print(f"Erreur lors de la sauvegarde JSON : {e}")
        return False

def charger_categories_json(filename="categories_summary.json"):

    if not os.path.exists(filename):
        print(f"Le fichier {filename} n'existe pas.")
        return {}

    try:
        with open(filename, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data
    except json.JSONDecodeError as e:
        print(f"Erreur de lecture du fichier JSON (format invalide) : {e}")
        return {}
    except Exception as e:
        print(f"Erreur lors du chargement des catégories depuis le JSON : {e}")
        return {}


def obtenir_liste_categories(filename="categories_summary.json"):

    data = charger_categories_json(filename)
    categories = data.get("categories", [])
    return [cat["nom_categorie"] for cat in categories if "nom_categorie" in cat]


def sauvegarder_donnees_json(data, filename="categories_summary.json"):

    try:
        if "metadata" not in data:
            data["metadata"] = {}

        data["metadata"]["date_export"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        data["metadata"]["nombre_total_categories"] = len(data.get("categories", []))
        
        # Recalcul du total global de produits réels
        total_prods = sum(len(c.get("produits", [])) for c in data.get("categories", []))
        data["metadata"]["nombre_total_produits"] = total_prods

        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        return True
    except Exception as e:
        print(f"Erreur lors de l'écriture dans le fichier JSON : {e}")
        return False


def ajouter_categorie(nom_categorie, filename="categories_summary.json"):

    nom_categorie = nom_categorie.strip()
    if not nom_categorie:
        return False, "Le nom de la catégorie ne peut pas être vide."
    data = charger_categories_json(filename)

    if not data:
        data = {
            "metadata": {
                "date_export": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "nombre_total_categories": 0,
                "nombre_total_produits": 0
            },
            "categories": []
        }

    categories = data.get("categories", [])

    for cat in categories:
        if cat.get("nom_categorie", "").strip().lower() == nom_categorie.lower():
            return False, f"La catégorie '{nom_categorie}' existe déjà."
    nouvelle_cat = {
        "nom_categorie": nom_categorie,
        "total_produits": 0,
        "total_quantite_stock": 0,
        "valeur_stock_vente": 0.0,
        "valeur_stock_achat": 0.0,
        "nb_produits_alerte": 0,
        "nb_produits_rupture": 0,
        "prix_moyen_vente": 0.0,
        "produits": []
    }

    categories.append(nouvelle_cat)
    data["categories"] = categories

    if sauvegarder_donnees_json(data, filename):
        return True, f"La catégorie '{nom_categorie}' a été ajoutée avec succès."
    else:
        return False, "Erreur lors de l'enregistrement de la nouvelle catégorie."


def _mettre_a_jour_categorie_dans_excel(chemin_excel, ancien_nom, nouveau_nom):

    if not chemin_excel or not Path(chemin_excel).exists():
        return False, 0

    try:
        wb = openpyxl.load_workbook(chemin_excel)
        ws = wb.active

        headers = [str(cell.value or "").strip().lower() for cell in ws[1]]
        cat_col = _trouver_index_colonne(headers, ["catégorie", "categorie", "cat"], 3)

        nb_modifications = 0
        for row in range(2, ws.max_row + 1):
            cell_val = str(ws.cell(row=row, column=cat_col).value or "").strip()
            if cell_val.lower() == ancien_nom.lower():
                ws.cell(row=row, column=cat_col, value=nouveau_nom)
                nb_modifications += 1

        if nb_modifications > 0:
            wb.save(chemin_excel)

        return True, nb_modifications
    except PermissionError:
        print(f"Erreur de permission : le fichier {chemin_excel} est ouvert.")
        return False, 0
    except Exception as e:
        print(f"Erreur lors de la mise à jour de {chemin_excel} : {e}")
        return False, 0


def modifier_categorie(ancien_nom, nouveau_nom, filename="categories_summary.json"):
    ancien_nom = ancien_nom.strip()
    nouveau_nom = nouveau_nom.strip()

    if not ancien_nom or not nouveau_nom:
        return False, "Les noms de catégorie ne peuvent pas être vides."

    if ancien_nom.lower() == nouveau_nom.lower():
        return False, "Le nouveau nom est identique à l'ancien."

    data = charger_categories_json(filename)
    if not data:
        return False, "Impossible de charger les données du fichier JSON."

    categories = data.get("categories", [])

    for cat in categories:
        if cat.get("nom_categorie", "").strip().lower() == nouveau_nom.lower():
            return False, f"La catégorie '{nouveau_nom}' existe déjà."

    # 2. Recherche de la catégorie dans le JSON
    cat_cible = None
    for cat in categories:
        if cat.get("nom_categorie", "").strip().lower() == ancien_nom.lower():
            cat_cible = cat
            break

    if not cat_cible:
        return False, f"La catégorie '{ancien_nom}' n'a pas été trouvée."

    path_boutique, path_magasin = _get_excel_paths()

    ok_b, modifs_b = _mettre_a_jour_categorie_dans_excel(path_boutique, ancien_nom, nouveau_nom)
    ok_m, modifs_m = _mettre_a_jour_categorie_dans_excel(path_magasin, ancien_nom, nouveau_nom)

    if not ok_b or not ok_m:
        return False, "Impossible de mettre à jour les fichiers Excel. Vérifiez qu'ils ne sont pas ouverts dans un autre programme."
    cat_cible["nom_categorie"] = nouveau_nom
    produits = cat_cible.get("produits", [])
    for prod in produits:
        if "categorie" in prod:
            prod["categorie"] = nouveau_nom
        elif "catégorie" in prod:
            prod["catégorie"] = nouveau_nom

    if sauvegarder_donnees_json(data, filename):
        total_modifs = modifs_b + modifs_m
        return True, f"La catégorie '{ancien_nom}' a été renommée en '{nouveau_nom}' ({total_modifs} produit(s) mis à jour dans les stocks)."
    else:
        return False, "Erreur lors de la sauvegarde du fichier JSON après modification."


def _verifier_categorie_dans_excel(chemin_excel, nom_categorie):

    if not chemin_excel or not Path(chemin_excel).exists():
        return 0, 0  # (nb_produits, total_stock)

    try:
        wb = openpyxl.load_workbook(chemin_excel, data_only=True)
        ws = wb.active
        
        headers = [str(cell.value or "").strip().lower() for cell in ws[1]]
        
        cat_col = _trouver_index_colonne(headers, ["catégorie", "categorie", "cat"], 3)
        stock_col = _trouver_index_colonne(headers, ["quantite", "quantité", "stock"], 8)

        nb_produits = 0
        total_stock = 0

        for row in range(2, ws.max_row + 1):
            cat_val = str(ws.cell(row=row, column=cat_col).value or "").strip()
            if cat_val.lower() == nom_categorie.lower():
                nb_produits += 1
                qte = ws.cell(row=row, column=stock_col).value or 0
                try:
                    total_stock += int(float(qte))
                except (ValueError, TypeError):
                    pass

        return nb_produits, total_stock
    except Exception as e:
        print(f"Erreur lors de la lecture de {chemin_excel} : {e}")
        return 0, 0


def supprimer_categorie(nom_categorie, filename="categories_summary.json"):
    nom_categorie = nom_categorie.strip()
    if not nom_categorie:
        return False, "Le nom de la catégorie ne peut pas être vide."

    # 1. Vérification dans les fichiers Excel (Boutique & Magasin)
    path_boutique, path_magasin = _get_excel_paths()

    prod_b, qte_b = _verifier_categorie_dans_excel(path_boutique, nom_categorie)
    prod_m, qte_m = _verifier_categorie_dans_excel(path_magasin, nom_categorie)

    total_produits_excel = prod_b + prod_m
    total_stock_excel = qte_b + qte_m

    if total_produits_excel > 0 or total_stock_excel > 0:
        details = []
        if prod_b > 0:
            details.append(f"Boutique: {prod_b} produit(s) / {qte_b} en stock")
        if prod_m > 0:
            details.append(f"Magasin: {prod_m} produit(s) / {qte_m} en stock")
        
        details_str = " | ".join(details)
        return False, (
            f"Impossible de supprimer la catégorie '{nom_categorie}' : "
            f"des articles y sont encore rattachés dans les stocks ({details_str})."
        )

    # 2. Vérification et suppression dans le fichier JSON
    data = charger_categories_json(filename)
    if not data:
        return False, "Impossible de charger les données du fichier JSON."

    categories = data.get("categories", [])
    cat_a_supprimer = None

    for cat in categories:
        if cat.get("nom_categorie", "").strip().lower() == nom_categorie.lower():
            cat_a_supprimer = cat
            break

    if not cat_a_supprimer:
        return False, f"La catégorie '{nom_categorie}' n'existe pas."

    nb_produits_json = len(cat_a_supprimer.get("produits", []))
    total_stock_json = cat_a_supprimer.get("total_quantite_stock", 0)

    if nb_produits_json > 0 or total_stock_json > 0:
        return False, (
            f"Impossible de supprimer la catégorie '{nom_categorie}' : "
            f"elle contient encore {nb_produits_json} produit(s) ({total_stock_json} article(s) en stock) dans le résumé JSON."
        )

    # 3. Validation et sauvegarde
    categories.remove(cat_a_supprimer)
    data["categories"] = categories

    if sauvegarder_donnees_json(data, filename):
        return True, f"La catégorie '{nom_categorie}' a été supprimée avec succès."
    else:
        return False, "Erreur lors de la sauvegarde après suppression."