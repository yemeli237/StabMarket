import pandas as pd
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
    fichier_path, _ = QFileDialog.getOpenFileName(
        parent,
        "Sélectionner un fichier Excel",
        "",
        "Fichiers Excel (*.xlsx *.xls)",
    )

    # 2. Si l'utilisateur annule, on sort proprement
    if not fichier_path:
        return None

    # 3. Lecture du fichier
    try:
        data=pd.read_excel(fichier_path, sheet_name=sheet_name)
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



