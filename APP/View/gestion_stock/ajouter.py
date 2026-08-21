import os
import pandas as pd
from datetime import datetime

def identifiant():
    # Récupérer la date et l'heure actuelles
    maintenant = datetime.now()

    # Afficher le résultat brut
    # print("Date et heure :", maintenant)

    # Afficher sous un format propre (JJ/MM/AAAA HH:MM:SS)
    format_propre = f"PROD_{maintenant.strftime("%y%m%d%H%M%S")}"
    return format_propre


def enregistrer_dans_excel(product_data: dict, chemin_excel: str,identifiant:str) -> None:
    """Ajoute un produit au fichier Excel. Crée le fichier s'il n'existe pas."""            
    ligne = pd.DataFrame([product_data])
    ligne.insert(0,"identifiant",[identifiant])
    if os.path.exists(chemin_excel):
        df_existant = pd.read_excel(chemin_excel)
        df_final = pd.concat([df_existant, ligne], ignore_index=True)
    else:
        df_final = ligne

    df_final.to_excel(chemin_excel, index=True)