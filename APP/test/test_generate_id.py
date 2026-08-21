import json
import os
from datetime import datetime


def generer_id_vente():

    fichier = "facture_id.json"

    # Vérifier si le fichier existe
    if os.path.exists(fichier):

        with open(fichier, "r") as f:
            donnees = json.load(f)
        dernier_id = donnees["dernier_id"]
        numero_vente = int(dernier_id[:2])
        numero_vente = numero_vente + 1

    else:
        numero_vente = 1

    date = datetime.now()

    jour = date.strftime("%d")
    mois = date.strftime("%m")
    annee = date.strftime("%Y")
    
    numero = str(numero_vente).zfill(2)

    id_vente = numero + jour + mois + annee
    donnees = {
        "dernier_id": id_vente
    }

    with open(fichier, "w") as f:
        json.dump(donnees, f, indent=4)
    return id_vente