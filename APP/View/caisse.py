# This Python file uses the following encoding: utf-8
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))

import test.test_logique as test
from PySide6.QtWidgets import QApplication, QMainWindow, QWidget, QPushButton, QFrame, QMessageBox, QTableWidgetItem, QHeaderView
import pandas as pd

# Important:
# You need to run the following command to generate the ui_form.py file
#     pyside6-uic form.ui -o ui_form.py, or
#     pyside2-uic form.ui -o ui_form.py
from ui_form import Ui_MainWindow

class MainWindow(QMainWindow):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.product_table = self.ui.product_table

        # Chargemet des donnees : DataFrame original
        # Contenu de toutes les donnees inialement charches
        self.data = self.load()
        self.charger_categories()

        # Connection des boutons aux fonctions
        self.ui.search_bar.textChanged.connect(self.rechercher)
        self.ui.btn_actualisation.clicked.connect(self.load)
        self.ui.filter_categorie.currentTextChanged.connect(self.filtrer)
        
    def load(self):
        self.data = test.charger_fichier_excel()
        self.afficher(self.data)
        return self.data

    def charger_categories(self):

        self.ui.filter_categorie.clear()

        self.ui.filter_categorie.addItem("Toutes les catégories")

        categories = self.data["categorie"].unique()

        for categorie in categories:
            self.ui.filter_categorie.addItem(str(categorie))

    def rechercher(self, texte):
        texte = texte.strip().lower()

        # Si la recherche est vide
        if texte == "":
            self.afficher(self.data)
            return

        resultat = []

        # Parcourir toutes les lignes du DataFrame
        for index, ligne in self.data.iterrows():

            trouve = False

            # Parcourir toutes les colonnes de la ligne
            for valeur in ligne:
                valeur = str(valeur).lower()

                # Verifier si le texte recherche est present
                if texte in valeur:
                    trouve = True
                    break

            if trouve:
                resultat.append(ligne)

        # Transformer la liste en DataFrame
        resultat = pd.DataFrame(resultat)

        # Afficher les resultats
        self.afficher(resultat)

    def filtrer(self, valeur):
        if valeur == "Toutes les catégories":
            self.afficher(self.data)
            return

        resultat = []

        # Parcourir les lignes
        for index, ligne in self.data.iterrows():

            categorie = str(ligne["categorie"])

            if categorie == valeur:
                resultat.append(ligne)

        # Transformer la liste en DataFrame
        resultat = pd.DataFrame(resultat)

        # Afficher le résultat
        self.afficher(resultat)


    def afficher(self, data):

        self.product_table.clear()

        self.product_table.setRowCount(data.shape[0])
        self.product_table.setColumnCount(data.shape[1])

        self.product_table.setHorizontalHeaderLabels(
            data.columns.astype(str).tolist()
        )

        for i in range(data.shape[0]):
            for j in range(data.shape[1]):

                valeur = data.iloc[i, j]

                if pd.isna(valeur):
                    valeur = ""

                self.product_table.setItem(
                    i,
                    j,
                    QTableWidgetItem(str(valeur))
                )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    widget = MainWindow()
    widget.show()
    sys.exit(app.exec())
    self.ui.tableWidget.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

    