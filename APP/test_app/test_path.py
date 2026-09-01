import json
from pathlib import Path

# BOUTIQUE (chemin.json)

def ecrire_chemin(chemin: str | Path, fichier_json: str | Path = "chemin.json") -> None:
    """Écrit le chemin de la boutique dans chemin.json."""
    chemin = Path(chemin)
    fichier_json = Path(fichier_json)

    data = {
        "chemin_acces": str(chemin.resolve()),
        "existe": chemin.exists(),
        "est_fichier": chemin.is_file(),
        "est_dossier": chemin.is_dir(),
        "nom": chemin.name,
        "extension": chemin.suffix
    }

    try:
        fichier_json.parent.mkdir(parents=True, exist_ok=True)
        with open(fichier_json, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        print(f"Chemin boutique écrit avec succès dans '{fichier_json}'")
    except Exception as e:
        print(f"Erreur lors de l'écriture dans '{fichier_json}': {e}")


def lire_chemin(fichier_json: str | Path = "chemin.json") -> str | None:
    """Lit le chemin de la boutique depuis chemin.json."""
    fichier_json = Path(fichier_json)

    if not fichier_json.exists():
        print(f"Le fichier '{fichier_json}' n'existe pas.")
        return None

    try:
        with open(fichier_json, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                print(f"Le fichier '{fichier_json}' est vide.")
                return None
            
            data = json.loads(content)
            if isinstance(data, dict) and "chemin_acces" in data:
                return data["chemin_acces"]
            else:
                print(f"La clé 'chemin_acces' est absente de '{fichier_json}'.")
                return None

    except (json.JSONDecodeError, OSError) as e:
        print(f"Erreur de lecture de '{fichier_json}' : {e}")
        return None


# MAGASIN

def ecrire_chemin_magasin(chemin: str | Path, fichier_json: str | Path = "chemin_magazin.json") -> None:
    """Écrit le chemin du magasin dans chemin_magazin.json."""
    chemin = Path(chemin)
    fichier_json = Path(fichier_json)

    data = {
        "chemin_acces": str(chemin.resolve()),
        "existe": chemin.exists(),
        "est_fichier": chemin.is_file(),
        "est_dossier": chemin.is_dir(),
        "nom": chemin.name,
        "extension": chemin.suffix
    }

    try:
        fichier_json.parent.mkdir(parents=True, exist_ok=True)
        with open(fichier_json, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        print(f"Chemin magasin écrit avec succès dans '{fichier_json}'")
    except Exception as e:
        print(f"Erreur lors de l'écriture dans '{fichier_json}': {e}")


def lire_chemin_magasin(fichier_json: str | Path = "chemin_magazin.json") -> str | None:
    """Lit le chemin du magasin depuis chemin_magazin.json."""
    fichier_json = Path(fichier_json)

    if not fichier_json.exists():
        print(f"Le fichier '{fichier_json}' n'existe pas.")
        return None

    try:
        with open(fichier_json, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                print(f"Le fichier '{fichier_json}' est vide.")
                return None
            
            data = json.loads(content)
            if isinstance(data, dict) and "chemin_acces" in data:
                return data["chemin_acces"]
            else:
                print(f"La clé 'chemin_acces' est absente de '{fichier_json}'.")
                return None

    except (json.JSONDecodeError, OSError) as e:
        print(f"Erreur de lecture de '{fichier_json}' : {e}")
        return None