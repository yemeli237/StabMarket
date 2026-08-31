import os
import sys
import subprocess
import platform


def imprimer_pdf(chemin_fichier: str) -> None:
    """
    Envoie un fichier PDF à l'imprimante par défaut.
    Lève une exception si l'impression échoue, pour être
    interceptée par l'appelant (ex: on_imprimer_facture).
    """
    if not os.path.exists(chemin_fichier):
        raise FileNotFoundError(f"Le fichier n'existe pas : {chemin_fichier}")

    systeme = platform.system()

    if systeme == "Windows":
        # Utilise l'action "print" associée au type de fichier (Adobe Reader, Edge, etc.)
        try:
            #os.startfile(chemin_fichier, "print")
            cmd=f'start-process -filepath "{chemin_fichier}"-verb print -wait'
            resultat =subprocess.run(
            ["powershell", "-command",cmd],
            capture_output=True,
            text=True
            )
        except OSError as e:
            raise RuntimeError(
                "Impossible d'imprimer : aucune application par défaut "
                "n'est associée à l'impression des PDF."
            ) from e

    elif systeme == "Darwin":  # macOS
        resultat = subprocess.run(
            ["lp", chemin_fichier],
            capture_output=True,
            text=True
        )

        if resultat.returncode != 0:
            raise RuntimeError(f"Erreur d'impression (lp) : {resultat.stderr.strip()}")

    elif systeme == "Linux":
        resultat = subprocess.run(
            ["lp", chemin_fichier],
            capture_output=True,
            text=True
        )
        if resultat.returncode != 0:
            raise RuntimeError(f"Erreur d'impression (lp) : {resultat.stderr.strip()}")

    else:
        raise NotImplementedError(f"Impression non prise en charge sur {systeme}")
    

# suppression du fichier et orchestration de l'imprimerie
from PySide6.QtWidgets import QMessageBox  

def on_imprimer_facture(self):
    if not self.chemin_derniere_facture or not os.path.exists(self.chemin_derniere_facture):
        QMessageBox.warning(
            self,
            "Aucune facture",
            "Générez d'abord une facture avant de l'imprimer."
        )
        return

    # On sauvegarde le chemin dans une variable locale
    fichier_a_imprimer = self.chemin_derniere_facture

    try:
        # 1. Impression synchrone
        imprimer_pdf(fichier_a_imprimer)

        # 2. Réinitialisation de la variable et suppression du fichier
        self.chemin_derniere_facture = None
        if platform.system() !="windows":
            if os.path.exists(fichier_a_imprimer):
                os.remove(fichier_a_imprimer)

        QMessageBox.information(
            self,
            "Impression",
            "La facture a été envoyée à l'imprimante et le fichier temporaire a été supprimé."
        )

    except Exception as e:
        QMessageBox.critical(
            self,
            "Erreur d'impression",
            str(e)
        )
