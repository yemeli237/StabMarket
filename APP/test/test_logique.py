import json
import os
import sys
from pathlib import Path
from datetime import datetime
sys.path.append(str(Path(__file__).resolve().parent.parent))

import pandas as pd
import test.test_path as tp
from PyQt6.QtWidgets import QFileDialog, QWidget, QMessageBox

def charger_fichier_excel(
    parent: QWidget = None,
    sheet_name: str | int = 0,
) -> pd.DataFrame | None:
    """Ouvre une boîte de dialogue pour sélectionner un fichier Excel
    et retourne son contenu sous forme de DataFrame Pandas.

    Args:
        parent: Widget parent pour la boîte de dialogue.
        sheet_name: Nom ou index de la feuille à charger (0 = première
            feuille par défaut). Passer None pour charger toutes les
            feuilles sous forme de dict {nom_feuille: DataFrame}.

    Returns:
        Le DataFrame chargé, ou None si l'utilisateur annule la
        sélection ou si une erreur survient à la lecture (une
        QMessageBox affiche alors le détail de l'erreur).
    """
    # 1. Ouverture de la fenêtre de sélection de fichier
    if tp.lire_chemin() is None :
        fichier_path, _ = QFileDialog.getOpenFileName(
            parent,
            "Sélectionner un fichier Excel",
            "",
            "Fichiers Excel (*.xlsx *.xls)",
        )
    else :
        fichier_path = tp.lire_chemin()

    if not fichier_path:
        return None

    # 2. Si l'utilisateur annule, on sort proprement

    # 3. Lecture du fichier
    try:
        data=pd.read_excel(fichier_path, sheet_name=sheet_name)
        print("Fichier_path =", fichier_path)
        fichier_path = tp.ecrire_chemin(fichier_path)
        return data
    except FileNotFoundError:
        QMessageBox.critical(
            parent, "Fichier introuvable",
            f"Le fichier n'existe pas ou n'est plus accessible :\n{fichier_path}",
        )
    except ValueError as e:
        QMessageBox.critical(
            parent, "Fichier invalide",
            f"Le fichier semble corrompu ou dans un format non supporté :\n{e}",
        )
    except PermissionError:
        QMessageBox.critical(
            parent, "Accès refusé",
            "Le fichier est peut-être ouvert dans une autre application.",
        )
    except Exception as e:
        QMessageBox.critical(
            parent, "Erreur inattendue",
            f"Impossible de lire le fichier :\n{e}",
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

    # --- En-tête ---
    elements.append(Paragraph("FACTURE", styles["Title"]))
    elements.append(Spacer(1, 0.5 * cm))
    elements.append(Paragraph(f"Numéro : {numero_facture}", styles["Normal"]))
    elements.append(Paragraph(f"Client : {client}", styles["Normal"]))
    elements.append(Paragraph(f"Vendeur : {vendeur}", styles["Normal"]))
    elements.append(
        Paragraph(f"Date : {datetime.now().strftime('%d/%m/%Y %H:%M')}", styles["Normal"])
    )
    elements.append(Spacer(1, 1 * cm))

    # --- Tableau des produits ---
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

def sauvegarder_categories_json(products_db, filename="categories_summary.json"):
    """
    Analyse la liste des produits et met à jour le rapport structuré des catégories
    dans un fichier JSON sans supprimer les catégories existantes créées à la main.
    """
    if not products_db:
        print("Aucun produit à traiter pour la sauvegarde JSON.")
        return False

    # 1. Charger les catégories existantes depuis le JSON s'il existe
    categories_dict = {}
    donnees_existantes = charger_categories_json(filename)
    
    if donnees_existantes and "categories" in donnees_existantes:
        for cat in donnees_existantes["categories"]:
            nom = cat.get("nom_categorie")
            if nom:
                # On réinitialise les compteurs pour le recalcul, mais on conserve la catégorie !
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

    # 2. Remplir / Mettre à jour avec les produits de products_db
    for product in products_db:
        if not isinstance(product, dict):
            continue

        ref = product.get("ref") or product.get("Ref") or product.get("Id")
        nom = product.get("nom") or product.get("Nom")

        if not nom and not ref:
            continue

        cat_nom = str(product.get("categorie") or product.get("Categorie") or "Non classé").strip()
        if not cat_nom:
            cat_nom = "Non classé"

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

        try:
            stock = int(product.get("stock") or product.get("Quantite") or 0)
        except (ValueError, TypeError):
            stock = 0

        try:
            prix_v = float(product.get("prix") or product.get("Prix_v") or 0.0)
        except (ValueError, TypeError):
            prix_v = 0.0

        try:
            prix_a = float(product.get("prix_achat") or product.get("Prix_a") or 0.0)
        except (ValueError, TypeError):
            prix_a = 0.0

        try:
            seuil = int(product.get("seuil_alerte", 5))
        except (ValueError, TypeError):
            seuil = 5

        cat_data["total_produits"] += 1
        cat_data["total_quantite_stock"] += stock
        cat_data["valeur_stock_vente"] += stock * prix_v
        cat_data["valeur_stock_achat"] += stock * prix_a

        if stock == 0:
            cat_data["nb_produits_rupture"] += 1
        elif stock <= seuil:
            cat_data["nb_produits_alerte"] += 1

        cat_data["produits"].append({
            "ref": ref,
            "nom": nom,
            "date": product.get("date") or product.get("Date"),
            "stock": stock,
            "prix_vente": prix_v,
            "prix_achat": prix_a,
            "statut": product.get("statut_text") or product.get("Statut")
        })

    # 3. Finalisation de la liste
    categories_list = []
    nombre_total_produits_valides = 0

    for cat_nom, data in categories_dict.items():
        total_prods = data["total_produits"]
        nombre_total_produits_valides += total_prods

        data["valeur_stock_vente"] = round(data["valeur_stock_vente"], 2)
        data["valeur_stock_achat"] = round(data["valeur_stock_achat"], 2)

        somme_prix = sum(p["prix_vente"] for p in data["produits"])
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
    """
    Charge les données des catégories enregistrées dans le fichier JSON.
    """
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
    """
    Récupère uniquement les noms de toutes les catégories.
    """
    data = charger_categories_json(filename)
    categories = data.get("categories", [])
    return [cat["nom_categorie"] for cat in categories if "nom_categorie" in cat]


def sauvegarder_donnees_json(data, filename="categories_summary.json"):
    """
    Maintient les métadonnées globales à jour et enregistre le fichier JSON.
    """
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
    """
    Ajoute une nouvelle catégorie vide dans le fichier JSON.
    """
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


def modifier_categorie(ancien_nom, nouveau_nom, filename="categories_summary.json"):
    """
    Renomme une catégorie existante.
    """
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

    trouve = False
    for cat in categories:
        if cat.get("nom_categorie", "").strip().lower() == ancien_nom.lower():
            cat["nom_categorie"] = nouveau_nom
            trouve = True
            break

    if not trouve:
        return False, f"La catégorie '{ancien_nom}' n'a pas été trouvée."

    if sauvegarder_donnees_json(data, filename):
        return True, f"La catégorie '{ancien_nom}' a été renommée en '{nouveau_nom}'."
    else:
        return False, "Erreur lors de la sauvegarde après modification."


def supprimer_categorie(nom_categorie, filename="categories_summary.json"):
    """
    Supprime une catégorie du fichier JSON uniquement si elle est vide.
    """
    nom_categorie = nom_categorie.strip()
    if not nom_categorie:
        return False, "Le nom de la catégorie ne peut pas être vide."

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

    nb_produits = len(cat_a_supprimer.get("produits", []))
    total_stock = cat_a_supprimer.get("total_quantite_stock", 0)

    if nb_produits > 0 or total_stock > 0:
        return False, (
            f"Impossible de supprimer la catégorie '{nom_categorie}' : "
            f"elle contient encore {nb_produits} produit(s) ({total_stock} article(s) en stock)."
        )

    categories.remove(cat_a_supprimer)
    data["categories"] = categories

    if sauvegarder_donnees_json(data, filename):
        return True, f"La catégorie '{nom_categorie}' a été supprimée avec succès."
    else:
        return False, "Erreur lors de la sauvegarde après suppression."