import sys
from pathlib import Path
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
    numero_facture: str = "0001",
    colonne_nom: str = "Nom",
    colonne_prix: str = "Prix",
    colonne_quantite: str = "quantite_vendue",
) -> None:
    """Génère une facture PDF à partir des produits vendus.

    Args:
        produits_vendus: DataFrame contenant les lignes vendues, avec au
            minimum les colonnes nom, prix unitaire et quantité vendue.
        chemin_sortie: Chemin du fichier PDF à créer (ex: "facture.pdf").
        client: Nom du client pour lequel la facture est établie.
        numero_facture: Numéro/référence de la facture.
        colonne_nom: Nom de la colonne contenant le nom du produit.
        colonne_prix: Nom de la colonne contenant le prix unitaire.
        colonne_quantite: Nom de la colonne contenant la quantité vendue.

    Raises:
        ValueError: si une colonne requise est manquante.
    """
    colonnes_requises = {colonne_nom, colonne_prix, colonne_quantite}
    colonnes_manquantes = colonnes_requises - set(produits_vendus.columns)
    if colonnes_manquantes:
        raise ValueError(f"Colonne(s) manquante(s) : {', '.join(colonnes_manquantes)}")

    styles = getSampleStyleSheet()
    elements = []

    # --- En-tête ---
    elements.append(Paragraph("FACTURE", styles["Title"]))
    elements.append(Spacer(1, 0.5 * cm))
    elements.append(Paragraph(f"Numéro : {numero_facture}", styles["Normal"]))
    elements.append(Paragraph(f"Client : {client}", styles["Normal"]))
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

    doc = SimpleDocTemplate(chemin_sortie, pagesize=A4)
    doc.build(elements)


   