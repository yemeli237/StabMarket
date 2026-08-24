import os
import sys
import json
from datetime import datetime
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

import test.test_logique as test
import test.test_generate_id as tg
import test.impression as sprint
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QPushButton, QFrame, 
                             QMessageBox, QTableWidgetItem, QHeaderView, QAbstractItemView, 
                             QSpinBox, QHBoxLayout, QInputDialog)
from PySide6.QtGui import QIcon
from PySide6.QtCore import (QCoreApplication, QMetaObject, Qt, QSize)
import pandas as pd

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

        self.client_name = ""
        
        # Chargement des données
        self.data = self.load()
    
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
    
        # Connexion des boutons aux fonctions
        self.ui.search_bar.textChanged.connect(self.rechercher)
        self.ui.btn_actualisation.clicked.connect(self.load)
        self.ui.filter_categorie.currentTextChanged.connect(self.filtrer)
        self.ui.btn_valid_shop.clicked.connect(self.paiement)
        self.ui.client_name_text.textChanged.connect(self.information_client)
        self.ui.btn_sprint.clicked.connect(self.impression)

    def get_current_user(self):
        """ Récupère les informations de l'utilisateur connecté depuis current_user.json """
        current_file = os.path.join(os.getcwd(), "current_user.json")
        if os.path.exists(current_file):
            try:
                with open(current_file, "r", encoding="utf-8") as f:
                    user_data = json.load(f)
                    return user_data
            except Exception:
                pass
        return {"fullname": "Inconnu", "username": "inconnu", "role": "Caissier"}

    def load(self):
        self.data = test.charger_fichier_excel()
        self.afficher(self.data)
        self.clear_detail()

        if self.data is not None and not self.data.empty:
            products_db = self.data.to_dict(orient="records")
            test.sauvegarder_categories_json(products_db)

        self.charger_categories()
        return self.data
    
    def charger_categories(self):
        self.ui.filter_categorie.blockSignals(True)
        self.ui.filter_categorie.clear()
        self.ui.filter_categorie.addItem("Toutes les catégories")

        try:
            data_json = test.charger_categories_json()
            categories = [cat.get("nom_categorie") for cat in data_json.get("categories", []) if cat.get("nom_categorie")]
        except Exception:
            categories = []

        if not categories and self.data is not None and "categorie" in self.data.columns:
            categories = [str(c) for c in self.data["categorie"].unique() if pd.notna(c)]

        for categorie in sorted(categories):
            self.ui.filter_categorie.addItem(str(categorie))

        self.ui.filter_categorie.blockSignals(False)

    def rechercher(self, texte):
        texte = texte.strip().lower()
    
        if texte == "":
            self.afficher(self.data)
            return
    
        resultat = []
        for index, ligne in self.data.iterrows():
            trouve = False
            for valeur in ligne:
                valeur = str(valeur).lower()
                if texte in valeur:
                    trouve = True
                    break
            if trouve:
                resultat.append(ligne)
    
        resultat = pd.DataFrame(resultat)
        self.afficher(resultat)
        self.clear_detail()
    
    def filtrer(self, valeur):
        if not valeur or valeur == "Toutes les catégories":
            self.afficher(self.data)
            return
    
        resultat = []
        for index, ligne in self.data.iterrows():
            categorie = str(ligne.get("categorie", ""))
            if categorie.strip().lower() == valeur.strip().lower():
                resultat.append(ligne)
    
        resultat = pd.DataFrame(resultat)
        self.afficher(resultat)
        self.clear_detail()

    def afficher(self, data):
        self.data_affichee = data
        colonnes_cachees = ["Numero", "description", "Id"]

        data_affichage = data.drop(columns=colonnes_cachees, errors="ignore")

        self.product_table.setRowCount(0)
        self.product_table.setRowCount(data_affichage.shape[0])
        self.product_table.setColumnCount(data_affichage.shape[1])

        self.product_table.setHorizontalHeaderLabels(data_affichage.columns.astype(str).tolist())

        for i in range(data_affichage.shape[0]):
            for j in range(data_affichage.shape[1]):
                valeur = data_affichage.iloc[i, j]
                if pd.isna(valeur):
                    valeur = ""

                cellule = QTableWidgetItem(str(valeur))
                self.product_table.setItem(i, j, cellule)

    def configurer_panier(self):
        self.panier_table.setColumnCount(3)
        self.panier_table.setHorizontalHeaderLabels([
            "Produit",
            "Quantité",
            "Retirer"
        ])
        self.panier_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
    
    def ajouter_au_panier(self, item):
        ligne = item.row()
        produit = self.data_affichee.iloc[ligne]
        nom = str(produit["Nom"])
        prix = float(produit["Prix_v"])
        prix_achat = float(produit.get("Prix", 0))
        stock = int(produit["Quantite"])
    
        for element in self.panier:
            if element["nom"] == nom:
                return
    
        self.panier.append({
            "nom": nom,
            "prix": prix,
            "prix_achat": prix_achat,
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

            # 1. Nom
            nom = produit["nom"]
            cellule_nom = QTableWidgetItem(nom)
            cellule_nom.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
            self.panier_table.setItem(ligne, 0, cellule_nom)

            # 2. Quantité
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

            # 3. Bouton Supprimer
            bouton = QPushButton()
            bouton.setIcon(icon_delete)
            bouton.setIconSize(QSize(16, 16))
            bouton.setFixedSize(32, 20)
            bouton.setStyleSheet(style_bouton_suppr)

            bouton.clicked.connect(
                lambda _, index=ligne: self.retirer_du_panier(index)
            )

            widget_bouton = QWidget()
            layout_bouton = QHBoxLayout(widget_bouton)
            layout_bouton.addWidget(bouton)
            layout_bouton.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout_bouton.setContentsMargins(0, 0, 0, 0)
            
            self.panier_table.setCellWidget(ligne, 2, widget_bouton)

    def vider_panier(self):
        self.panier.clear()
        self.afficher_panier()
        self.calculer_total()
        self.ui.client_name_text.setText('')
        self.ui.client_number_text.setText('')
        self.client_name = ""
    
    def modifier_quantite(self, index, valeur):
        self.panier[index]["quantite"] = valeur
        self.calculer_total()
    
    def retirer_du_panier(self, index):
        self.panier.pop(index)   
        self.afficher_panier()
        self.calculer_total()
    
    def calculer_total(self):
        total = sum(p["prix"] * p["quantite"] for p in self.panier)
        self.ui.panier_total_label.setText(f"Total : {total:,.0f} FCFA")

    def afficher_details(self, item):
        ligne = item.row()
        produit = self.data_affichee.iloc[ligne]

        nom = produit["Nom"]
        stock = produit["Quantite"]
        prix = produit["Prix_v"]
        description = produit["description"]

        self.ui.product_name.setText("Nom : " + str(nom))
        self.ui.product_quantite.setText("Quantité : " + str(stock))
        self.ui.product_cell_price.setText("Prix : " + str(prix) + " FCFA")
        self.ui.desctiption_text.setText(str(description))

    def clear_detail(self):
        self.ui.product_name.setText("Nom : ")
        self.ui.product_quantite.setText("Quantité : ")
        self.ui.product_cell_price.setText("Prix : ")
        self.ui.desctiption_text.setText('')

    def information_client(self, texte):
        self.client_name = texte.strip()
        return self.client_name

    def paiement(self):
        if len(self.panier) == 0:
            QMessageBox.warning(self, "Panier vide", "Le panier est vide.")
            return

        modes_paiement = ["Espèces", "Mobile Money", "Carte Bancaire", "Autres"]
        mode_choisi, ok = QInputDialog.getItem(
            self,
            "Mode de paiement",
            "Veuillez sélectionner le mode de paiement du client :",
            modes_paiement,
            0,
            False
        )

        if not ok or not mode_choisi:
            return

        produits_vendus = pd.DataFrame(self.panier)
        produits_vendus = produits_vendus.rename(columns={"quantite": "quantite_vendue"})
        
        numero_facture = tg.generer_id_vente()
        chemin = "facture_" + numero_facture + ".pdf"

        # Récupération de l'utilisateur connecté
        current_user = self.get_current_user()
        vendeur_nom = current_user.get("fullname") or current_user.get("username", "Inconnu")

        test.generer_facture_pdf(
            produits_vendus,
            chemin,
            client=self.client_name if self.client_name else "Client Anonyme",
            numero_facture=numero_facture,
            colonne_nom="nom",
            colonne_prix="prix",
            colonne_quantite="quantite_vendue",
            vendeur=vendeur_nom
        )

        self.enregistrer_vente_json(numero_facture, mode_choisi, current_user)
        self.mettre_a_jour_dashboard_json()

        QMessageBox.information(self, "Paiement", f"Paiement validé ({mode_choisi}). La facture a été générée.")
        self.clear_detail()
        self.vider_panier()

    def enregistrer_vente_json(self, id_vente, mode_paiement, user_info):
        """ Enregistre la transaction courante dans ventes.json avec le vendeur et le bénéfice exact """
        fichier_ventes = "ventes.json"
        ventes = []

        if os.path.exists(fichier_ventes):
            try:
                with open(fichier_ventes, "r", encoding="utf-8") as f:
                    ventes = json.load(f)
            except Exception:
                ventes = []

        articles_avec_benefice = []
        total_vente = 0.0
        benefice_total = 0.0

        for p in self.panier:
            qte = p.get("quantite", 1)
            prix_vente = p.get("Prix_v") or p.get("prix_v") or p.get("prix_vente") or p.get("prix", 0.0)
            prix_achat = p.get("prix_achat") if "prix_achat" in p else p.get("Prix") or p.get("prix", 0.0)
            
            total_article = prix_vente * qte
            benefice_article = (prix_vente - prix_achat) * qte
            
            total_vente += total_article
            benefice_total += benefice_article

            articles_avec_benefice.append({
                "nom": p.get("nom") or p.get("Nom", "Inconnu"),
                "prix_vente": prix_vente,
                "prix_achat": prix_achat,
                "quantite": qte,
                "benefice": benefice_article
            })

        nouvelle_vente = {
            "id_vente": id_vente,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "client": self.client_name if self.client_name else "Client Anonyme",
            "vendeur": {
                "id": user_info.get("id"),
                "fullname": user_info.get("fullname"),
                "username": user_info.get("username"),
                "role": user_info.get("role")
            },
            "mode_paiement": mode_paiement,
            "total": total_vente,
            "benefice_total": benefice_total,
            "articles": articles_avec_benefice
        }

        ventes.append(nouvelle_vente)

        with open(fichier_ventes, "w", encoding="utf-8") as f:
            json.dump(ventes, f, ensure_ascii=False, indent=4)

    def mettre_a_jour_dashboard_json(self):
        fichier_ventes = "ventes.json"
        
        dossier_exploration = "exploration"
        os.makedirs(dossier_exploration, exist_ok=True)
        fichier_dashboard = os.path.join(dossier_exploration, "dashboard_data.json")

        if not os.path.exists(fichier_ventes):
            return

        try:
            with open(fichier_ventes, "r", encoding="utf-8") as f:
                ventes = json.load(f)
        except Exception:
            return

        total_recette = sum(v.get("total", 0) for v in ventes)
        nb_ventes = len(ventes)
        
        ventes_par_date = {}
        ventes_par_produit = {}

        for v in ventes:
            date_str = v.get("date", "").split(" ")[0]
            if date_str:
                ventes_par_date[date_str] = ventes_par_date.get(date_str, 0) + v.get("total", 0)

            for art in v.get("articles", []):
                nom_p = art.get("nom")
                qte = art.get("quantite", 0)
                if nom_p:
                    ventes_par_produit[nom_p] = ventes_par_produit.get(nom_p, 0) + qte

        total_benefice = sum(v.get("benefice_total", 0) for v in ventes)
        data_dashboard = {
            "derniere_mise_a_jour": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "total_recette": total_recette,
            "total_benefice": total_benefice,
            "nombre_ventes": nb_ventes,
            "ventes_par_date": ventes_par_date,
            "ventes_par_produit": ventes_par_produit
        }

        with open(fichier_dashboard, "w", encoding="utf-8") as f:
            json.dump(data_dashboard, f, ensure_ascii=False, indent=4)

    def impression(self):
        pass


if __name__ == "__main__":
    app = QApplication(sys.argv)
    widget = MainWindow()
    widget.ui.product_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
    widget.show()
    sys.exit(app.exec())