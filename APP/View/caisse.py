import os
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))

import test.test_logique as test
import test.test_generate_id as tg
import test.impression as sprint
from PySide6.QtWidgets import QApplication, QMainWindow, QWidget, QPushButton, QFrame, QMessageBox, QTableWidgetItem, QHeaderView, QAbstractItemView, QSpinBox, QHBoxLayout
from PySide6.QtGui import QIcon
from PySide6.QtCore import (QCoreApplication, QMetaObject, Qt, QSize)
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
        self.panier_table = self.ui.table_panier
        
        header = self.product_table.horizontalHeader()
        
        header.setSectionResizeMode(QHeaderView.Interactive)
        
        self.product_table.setColumnWidth(0, 250)
        self.product_table.setColumnWidth(1, 150)
        self.product_table.setColumnWidth(2, 85)
        self.product_table.setColumnWidth(3, 85)
        self.product_table.setColumnWidth(4, 75)

        self.client_name = self.ui.client_name_text
        
        # Chargemet des donnees : DataFrame original
        # Contenu de toutes les donnees inialement chargees
        self.data = self.load()
        self.charger_categories()
    
        # Pour le Panier
        self.panier = []
        if self.data is not None:
            self.afficher(self.data)
            self.charger_categories()
    
        # Clic sur un produit
        self.product_table.itemClicked.connect(self.ajouter_au_panier)
        self.product_table.itemClicked.connect(self.afficher_details)
    
        # Configuration du panier
        self.configurer_panier()
    
        self.calculer_total()
    
        # Connection des boutons aux fonctions
        self.ui.search_bar.textChanged.connect(self.rechercher)
        self.ui.btn_actualisation.clicked.connect(self.load)
        self.ui.filter_categorie.currentTextChanged.connect(self.filtrer)
        self.ui.btn_valid_shop.clicked.connect(self.paiement)
        self.ui.client_name_text.textChanged.connect(self.information_client)
        self.ui.btn_sprint.clicked.connect(self.impression)

    
    def load(self):
        self.data = test.charger_fichier_excel()
        self.afficher(self.data)
        self.clear_detail()
        return self.data
    
    def charger_categories(self):
        self.ui.filter_categorie.clear()
        self.ui.filter_categorie.addItem("Toutes les catégories")
        categories = self.data["categorie"].unique()
        for categorie in categories:
            self.ui.filter_categorie.addItem(str(categorie))
    
    def rechercher(self, texte):
        texte = texte.strip().lower()
    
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
        self.clear_detail()
    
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
    
        self.afficher(resultat)
        self.clear_detail()
    
    
    def afficher(self, data):
        self.data_affichee = data
        colonnes_cachees = ["Numero", "description", "Id"]

        data_affichage = data.drop( columns=colonnes_cachees, errors="ignore" )

        self.product_table.setRowCount(0)
        self.product_table.setRowCount(data_affichage.shape[0])
        self.product_table.setColumnCount(data_affichage.shape[1])

        self.product_table.setHorizontalHeaderLabels( data_affichage.columns.astype(str).tolist() )

        for i in range(data_affichage.shape[0]):
            for j in range(data_affichage.shape[1]):
                valeur = data_affichage.iloc[i, j]
                if pd.isna(valeur):
                    valeur = ""

                cellule = QTableWidgetItem(str(valeur))
                self.product_table.setItem( i, j, cellule )
    
    # Configuration du Panier  :
    
    def configurer_panier(self):
    
        self.panier_table.setColumnCount(3)
    
        self.panier_table.setHorizontalHeaderLabels([
            "Produit",
            "Quantité",
            "Retirer"
        ])
    
        self.panier_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )
    
    def ajouter_au_panier(self, item):
    
        ligne = item.row()
        produit = self.data_affichee.iloc[ligne]
        nom = str(produit["Nom"])
        prix = float(produit["Prix_v"])
        stock = int(produit["Quantite"])
    
        for element in self.panier:
            if element["nom"] == nom:
                return
    
        self.panier.append({
            "nom": nom,
            "prix": prix,
            "stock": stock,
            "quantite": 1
        })
    
        self.afficher_panier()
        self.calculer_total()
    
    def afficher_panier(self):
        self.panier_table.setRowCount(0)

        header = self.panier_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch) 
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)    
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)   
        
        self.panier_table.setColumnWidth(1, 100) 
        self.panier_table.setColumnWidth(2, 50) 

        img_dir = os.path.join(os.getcwd(), "res", "image")
        icon_delete = QIcon(os.path.join(img_dir, "suprimer2.png"))

        style_spinbox = """
            QSpinBox {
                background-color: #303030;
                color: #ffffff;
                border: 1px solid #414141;
                border-radius: 4px;
                padding: 2px 4px;
                font-size: 18px;
                font-weight: bold;
            }
            QSpinBox:focus {
                border: 1px solid #087fc9;
            }
            QSpinBox::up-button, QSpinBox::down-button {
                color: white;
                width: 20px;
                background-color: #383838;
            }
            QSpinBox::up-button:hover, QSpinBox::down-button:hover {
                background-color: #087fc9;
            }
        """

        style_bouton_suppr = """
            QPushButton {
                background-color: transparent;
                border: 1px solid #414141;
                border-radius: 2px;
                padding: 1px;
                background-color: #dc3545;
                font-weight: 900;
            }
            QPushButton:hover {
                background-color: rgb(170, 27, 27);
                border: 1px solid #dc3545;
            }
            QPushButton:pressed {
                background-color: #c82333;
                border: 1px solid #bd2130;
            }
        """

        for ligne in range(len(self.panier)):
            produit = self.panier[ligne]
            self.panier_table.insertRow(ligne)

            # 1. Nom (Texte aligné à gauche et lisible)
            nom = produit["nom"]
            cellule_nom = QTableWidgetItem(nom)
            cellule_nom.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
            self.panier_table.setItem(ligne, 0, cellule_nom)

            # 2. Quantité (QSpinBox stylisé et bien lisible)
            quantite = QSpinBox()
            quantite.setMinimum(1)
            quantite.setMaximum(produit.get("stock"))
            quantite.setValue(produit["quantite"])
            quantite.setStyleSheet(style_spinbox)
            quantite.setAlignment(Qt.AlignmentFlag.AlignCenter)

            quantite.valueChanged.connect(
                lambda valeur, index=ligne: self.modifier_quantite(index, valeur)
            )
            self.panier_table.setCellWidget(ligne, 1, quantite)

            # 3. Bouton Supprimer (Centré proprement dans un QWidget conteneur pour éviter l'étirement)
            bouton = QPushButton()
            bouton.setIcon(icon_delete)
            bouton.setIconSize(QSize(16, 16))
            bouton.setFixedSize(32, 20)  # Taille fixe carrée
            bouton.setStyleSheet(style_bouton_suppr)

            bouton.clicked.connect(
                lambda _, index=ligne: self.retirer_du_panier(index)
            )

            # Conteneur pour centrer parfaitement le bouton dans sa cellule
            widget_bouton = QWidget()
            layout_bouton = QHBoxLayout(widget_bouton)
            layout_bouton.addWidget(bouton)
            layout_bouton.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout_bouton.setContentsMargins(0, 0, 0, 0)
            
            self.panier_table.setCellWidget(ligne, 2, widget_bouton)

    def vider_panier(self):
        for ligne in range(len(self.panier)):
            self.panier.pop()
        self.afficher_panier()
        self.calculer_total()
        self.ui.client_name_text.setText('')
        self.ui.client_number_text.setText('')
    
    
    def modifier_quantite(self, index, valeur):
        self.panier[index]["quantite"] = valeur
        self.calculer_total()
    
    def retirer_du_panier(self, index):
        self.panier.pop(index)   
        self.afficher_panier()
        self.calculer_total()
    
    def calculer_total(self):
        total = 0
        for produit in self.panier:
            prix = produit["prix"]
            quantite = produit["quantite"]
            total = total + (prix * quantite)
    
        self.ui.panier_total_label.setText(
            f"Total : {total:,.0f} FCFA"
        )

    # Pour les details et la description : 
    
    def afficher_details(self, item):
        ligne = item.row()

        # Recupere le produit dans la dataFrame
        produit = self.data_affichee.iloc[ligne]

        nom = produit["Nom"]
        stock = produit["Quantite"]
        prix = produit["Prix_v"]
        description = produit["description"]

        self.ui.product_name.setText("Nom : "+str(nom))
        self.ui.product_quantite.setText("Quantité : "+str(stock))
        self.ui.product_cell_price.setText("Prix : "+str(prix) + " FCFA")
        self.ui.desctiption_text.setText(str(description))

    def clear_detail(self):
        self.ui.product_name.setText("Nom : ")
        self.ui.product_quantite.setText("Quantité : ")
        self.ui.product_cell_price.setText("Prix : ")
        self.ui.desctiption_text.setText('')

    def information_client(self, texte) :
        self.client_name = texte.strip().lower()
        return self.client_name

    # Validation du paiement 
    def paiement(self):
        if len(self.panier) == 0:
            QMessageBox.warning(
                self,
                "Panier vide",
                "Le panier est vide."
            )
            return

        produits_vendus = pd.DataFrame(self.panier)

        produits_vendus = produits_vendus.rename(
            columns={
                "quantite": "quantite_vendue"
            }
        )
        numero_facture = tg.generer_id_vente()
        chemin ="facture_"+numero_facture+".pdf"

        test.generer_facture_pdf(
            produits_vendus,
            chemin,
            client=self.client_name,
            numero_facture=numero_facture,
            colonne_nom="nom",
            colonne_prix="prix",
            colonne_quantite="quantite_vendue"
        )

        QMessageBox.information(
            self,
            "Paiement",
            "La facture a été générée avec succès."
        )
        self.clear_detail()
        self.vider_panier()

    def impression(self) :
        ...

if __name__ == "__main__":

    app = QApplication(sys.argv)
    widget = MainWindow()
    widget.ui.product_table.horizontalHeader().setSectionResizeMode(
        QHeaderView.Stretch
    )
    widget.show()
    sys.exit(app.exec())
    
