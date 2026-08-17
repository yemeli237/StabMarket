import json
from pathlib import Path

def ecrire_chemin(chemin: str | Path, fichier_json: str = "chemin.json") -> None:
    chemin = Path(chemin)

    data = {
        "chemin_acces": str(chemin),
        "existe": chemin.exists(),
        "est_fichier": chemin.is_file(),
        "est_dossier": chemin.is_dir(),
        "nom": chemin.name,
        "extension": chemin.suffix
    }

    with open(fichier_json, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    print(f"Chemin écrit dans '{fichier_json}'")


def lire_chemin(fichier_json: str = "chemin.json") -> dict | None:

    try:
        with open(fichier_json, "r", encoding="utf-8") as f:
            path = json.load(f)
            return path['chemin_acces']
    except FileNotFoundError:
        print(f"Le fichier '{fichier_json}' n'existe pas.")
        return None
    except json.JSONDecodeError:
        print(f"Le fichier '{fichier_json}' n'est pas un JSON valide.")
        return None
