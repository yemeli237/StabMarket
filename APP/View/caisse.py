import os
import sys
import json
from datetime import datetime
from pathlib import Path

# Gestion des chemins pour PyInstaller
if getattr(sys, 'frozen', False):
    # Mode exécutable PyInstaller
    BASE_DIR = Path(sys._MEIPASS)
else:
    # Mode développement
    BASE_DIR = Path(__file__).resolve().parent.parent

# Ajouter les chemins au sys.path
sys.path.insert(0, str(BASE_DIR))
sys.path.insert(0, str(BASE_DIR / 'test_app'))

# Imports depuis test_app
from test_app import test_boutique
import test_app.test_logique as test
import test_app.test_generate_id as tg
import test_app.impression as sprint

from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QPushButton, QFrame, 
                             QMessageBox, QTableWidgetItem, QHeaderView, QAbstractItemView, 
                             QSpinBox, QDoubleSpinBox, QHBoxLayout, QInputDialog)
from PySide6.QtGui import QIcon, QFont
from PySide6.QtCore import (QCoreApplication, QMetaObject, Qt, QSize, QTimer)
import pandas as pd

# Import relatif pour PyInstaller
try:
    from ui_form import Ui_MainWindow
except ImportError:
    from View.ui_form import Ui_MainWindow

try:
    from settings.translation_manager import TranslationManager, tr
except ImportError:
    from View.settings.translation_manager import TranslationManager, tr

# import os
# import sys
# import json
# from datetime import datetime
# from pathlib import Path

# sys.path.append(str(Path(__file__).resolve().parent.parent))

# from test_app import test_boutique
# import test_app.test_logique as test
# import test_app.test_generate_id as tg
# import test_app.impression as sprint
# from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QPushButton, QFrame, 
#                              QMessageBox, QTableWidgetItem, QHeaderView, QAbstractItemView, 
#                              QSpinBox, QDoubleSpinBox, QHBoxLayout, QInputDialog)
# from PySide6.QtGui import QIcon, QFont
# from PySide6.QtCore import (QCoreApplication, QMetaObject, Qt, QSize, QTimer)
# import pandas as pd

# from ui_form import Ui_MainWindow
# from settings.translation_manager import TranslationManager, tr


class MainWindow(QMainWindow):

    def __init__(self, parent=None):
        super().__init__(parent)
    
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        
        # Initialiser le gestionnaire de traduction
        self.translation_manager = TranslationManager()
        
        # Charger la langue depuis les paramètres
        self.load_language_setting()
        
        # Charger le type de marché
        self.load_market_type()
    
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
        self.client_phone = ""
        self.client_location = ""
        self.data = None
        self.panier = []

        # Clic sur un produit
        self.product_table.itemClicked.connect(self.ajouter_au_panier)
        self.product_table.itemClicked.connect(self.afficher_details)
    
        # Configuration du panier
        self.configurer_panier()
        self.calculer_total()
        
        # Appliquer les traductions à l'interface
        self.retranslate_ui()
    
        # Connexion des boutons aux fonctions
        self.ui.search_bar.textChanged.connect(self.rechercher)
        self.ui.btn_actualisation.clicked.connect(self.load)
        self.ui.filter_categorie.currentTextChanged.connect(self.filtrer)
        self.ui.btn_valid_shop.clicked.connect(self.paiement)
        self.ui.client_name_text.textChanged.connect(self.information_client)
        self.ui.client_number_text.textChanged.connect(self.information_telephone)
        self.ui.client_location_text.textChanged.connect(self.information_localisation)
        self.ui.btn_sprint.clicked.connect(self.impression)

        # Rendre l'initialisation asynchrone pour laisser Qt finaliser le composant
        QTimer.singleShot(0, self.initialiser_application)

    def load_language_setting(self):
        """Charge la langue depuis settings.json"""
        try:
            settings_file = Path(__file__).resolve().parent / "settings.json"
            if settings_file.exists():
                with open(settings_file, "r", encoding="utf-8") as f:
                    settings = json.load(f)
                    language = settings.get("langue", "fr")
                    self.translation_manager.set_language(language)
        except Exception:
            # Utiliser la langue par défaut (français)
            self.translation_manager.set_language("fr")

    def load_market_type(self):
        """Charge le type de marché depuis settings.json"""
        self.type_marche = "formel"  # Valeur par défaut
        try:
            settings_file = Path(__file__).resolve().parent / "settings.json"
            if settings_file.exists():
                with open(settings_file, "r", encoding="utf-8") as f:
                    settings = json.load(f)
                    self.type_marche = settings.get("type_marche", "formel")
        except Exception:
            self.type_marche = "formel"

    def retranslate_ui(self):
        """Met à jour tous les textes de l'interface selon la langue actuelle."""
        # Mettre à jour les labels et boutons si nécessaire
        if hasattr(self.ui, 'search_bar'):
            self.ui.search_bar.setPlaceholderText(tr("search_placeholder", "caisse"))
        
        if hasattr(self.ui, 'client_name_text'):
            self.ui.client_name_text.setPlaceholderText(tr("client_name_label", "caisse"))
        
        if hasattr(self.ui, 'client_number_text'):
            self.ui.client_number_text.setPlaceholderText(tr("client_phone_label", "caisse"))
        
        if hasattr(self.ui, 'client_location_text'):
            self.ui.client_location_text.setPlaceholderText(tr("client_location_label", "caisse"))
        
        if hasattr(self.ui, 'btn_valid_shop'):
            self.ui.btn_valid_shop.setText(tr("validate_payment", "caisse"))
        
        if hasattr(self.ui, 'btn_sprint'):
            self.ui.btn_sprint.setText(tr("print_invoice", "caisse"))
        
        if hasattr(self.ui, 'btn_actualisation'):
            self.ui.btn_actualisation.setText(tr("refresh", "caisse"))
        
        # Mettre à jour le panier si des éléments existent
        if hasattr(self, 'panier') and self.panier:
            self.configurer_panier()
            self.afficher_panier()
            self.calculer_total()

    def initialiser_application(self):
        """ Déclenche le chargement initial une fois que l'UI est complètement prête """
        self.load()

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
        return {
            "fullname": tr("unknown_user", "caisse"), 
            "username": tr("unknown_user", "caisse").lower(), 
            "role": tr("role_caissier", "caisse")
        }

    def load(self):
        self.data = test.charger_fichier_excel(parent=self)
        if self.data is not None:
            # Filtrer pour ne garder que les produits avec quantité > 0
            self.data = self.filtrer_produits_disponibles(self.data)
            self.afficher(self.data)
            self.clear_detail()

            if not self.data.empty:
                products_db = self.data.to_dict(orient="records")
                test.sauvegarder_categories_json(products_db)

            self.charger_categories()
        return self.data
    
    def filtrer_produits_disponibles(self, data):
        """Filtre les produits pour ne garder que ceux avec une quantité > 0"""
        if data is None or data.empty:
            return data
        
        # Vérifier si la colonne "Quantite" existe
        if "Quantite" in data.columns:
            # Convertir en numérique et filtrer les quantités > 0
            data_copy = data.copy()
            data_copy["Quantite"] = pd.to_numeric(data_copy["Quantite"], errors='coerce').fillna(0)
            data_filtre = data_copy[data_copy["Quantite"] > 0]
            return data_filtre
        
        return data
    
    def charger_categories(self):
        self.ui.filter_categorie.blockSignals(True)
        self.ui.filter_categorie.clear()
        self.ui.filter_categorie.addItem(tr("all_categories", "caisse"))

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
        all_categories = tr("all_categories", "caisse")
        if not valeur or valeur == all_categories:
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
        colonnes_cachees = ["Numero", "description", "Id", 'Prix', 'seuil alerte']
        
        # Si le marché est formel, cacher aussi la colonne Prix_reduc
        if self.type_marche == "formel":
            colonnes_cachees.append('Prix_reduc')

        data_affichage = data.drop(columns=colonnes_cachees, errors="ignore")

        self.product_table.setRowCount(0)
        self.product_table.setRowCount(data_affichage.shape[0])
        self.product_table.setColumnCount(data_affichage.shape[1])

        self.product_table.setHorizontalHeaderLabels(data_affichage.columns.astype(str).tolist())

        # Définir la police pour les éléments du tableau des produits
        font = QFont()
        font.setPointSize(10)  # Taille de police standard

        for i in range(data_affichage.shape[0]):
            for j in range(data_affichage.shape[1]):
                valeur = data_affichage.iloc[i, j]
                if pd.isna(valeur):
                    valeur = ""

                cellule = QTableWidgetItem(str(valeur))
                cellule.setFont(font)  # Appliquer la même police
                self.product_table.setItem(i, j, cellule)

    def configurer_panier(self):
        # Configurer le panier avec une largeur appropriée
        if self.type_marche == "informel":
            # Pour le marché informel : nom, quantité, prix final, supprimer
            self.panier_table.setColumnCount(4)
            
            # Définir les en-têtes selon la langue
            headers = [
                tr("product", "caisse"),
                tr("quantity", "caisse"),
                tr("final_price", "caisse"),
                tr("remove", "caisse")
            ]
            self.panier_table.setHorizontalHeaderLabels(headers)
            
            # Définir les largeurs des colonnes
            self.panier_table.setColumnWidth(0, 220)  # Produit - colonne principale
            self.panier_table.setColumnWidth(1, 60)   # Quantité - réduite
            self.panier_table.setColumnWidth(2, 130)  # Prix final - augmentée
            self.panier_table.setColumnWidth(3, 60)   # Supprimer
        else:
            # Pour le marché formel : nom, quantité, supprimer
            self.panier_table.setColumnCount(3)
            
            # Définir les en-têtes selon la langue
            headers = [
                tr("product", "caisse"),
                tr("quantity", "caisse"),
                tr("remove", "caisse")
            ]
            self.panier_table.setHorizontalHeaderLabels(headers)
            
            # Définir les largeurs des colonnes
            self.panier_table.setColumnWidth(0, 300)  # Produit - colonne principale
            self.panier_table.setColumnWidth(1, 80)   # Quantité
            self.panier_table.setColumnWidth(2, 60)   # Supprimer
    
    def ajouter_au_panier(self, item):
        ligne = item.row()
        produit = self.data_affichee.iloc[ligne]
        nom = str(produit["Nom"])
        
        # Prix de vente normal (toujours utilisé comme prix de base)
        prix_vente = float(produit["Prix_v"])
        
        # Prix réduit (utilisé comme minimum pour le marché informel)
        prix_reduc = float(produit.get("Prix_reduc", prix_vente))
        
        prix_achat = float(produit.get("Prix", 0))
        stock = int(produit["Quantite"])
    
        for element in self.panier:
            if element["nom"] == nom:
                return
    
        self.panier.append({
            "nom": nom,
            "prix_vente": prix_vente,      # Prix de vente normal
            "prix_reduc": prix_reduc,      # Prix réduit (minimum)
            "prix_final": prix_vente,      # Prix final initial = prix de vente normal
            "prix_achat": prix_achat,
            "stock": stock,
            "quantite": 1
        })
    
        self.afficher_panier()
        self.calculer_total()
    
    def afficher_panier(self):
        self.panier_table.setRowCount(0)

        header = self.panier_table.horizontalHeader()
        
        # Configuration des modes de redimensionnement
        if self.type_marche == "informel":
            header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)  # Produit - s'étire
            header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)    # Quantité - fixe
            header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)    # Prix final - fixe
            header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)    # Supprimer - fixe
            
            # Largeurs des colonnes fixes
            self.panier_table.setColumnWidth(1, 60)   # Quantité - réduite
            self.panier_table.setColumnWidth(2, 130)  # Prix final - augmentée
            self.panier_table.setColumnWidth(3, 60)   # Supprimer
        else:
            header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)  # Produit - s'étire
            header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)    # Quantité - fixe
            header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)    # Supprimer - fixe
            
            # Largeurs des colonnes fixes
            self.panier_table.setColumnWidth(1, 80)   # Quantité
            self.panier_table.setColumnWidth(2, 60)   # Supprimer

        img_dir = os.path.join(os.getcwd(), "res", "image")
        icon_delete = QIcon(os.path.join(img_dir, "suprimer2.png"))

        # Police standard pour tous les éléments du panier (même taille que le tableau des produits)
        font = QFont()
        font.setPointSize(10)

        style_spinbox = """
            QSpinBox {
                background-color: #303030;
                color: #ffffff;
                border: 1px solid #414141;
                border-radius: 4px;
                padding: 2px 3px;
                font-size: 10pt;
                font-weight: normal;
                min-width: 45px;
            }
            QSpinBox:focus {
                border: 1px solid #087fc9;
            }
            QSpinBox::up-button, QSpinBox::down-button {
                color: white;
                width: 14px;
                background-color: #383838;
            }
            QSpinBox::up-button:hover, QSpinBox::down-button:hover {
                background-color: #087fc9;
            }
        """

        style_doublespinbox = """
            QSpinBox {
                background-color: #303030;
                color: #ffffff;
                border: 1px solid #414141;
                border-radius: 4px;
                padding: 2px 4px;
                font-size: 10pt;
                font-weight: normal;
                min-width: 90px;
            }
            QSpinBox:focus {
                border: 1px solid #087fc9;
            }
            QSpinBox::up-button, QSpinBox::down-button {
                color: white;
                width: 16px;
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
                font-size: 10pt;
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

            # 1. Nom du produit
            nom = produit["nom"]
            cellule_nom = QTableWidgetItem(nom)
            cellule_nom.setFont(font)  # Appliquer la même police que le tableau des produits
            cellule_nom.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
            self.panier_table.setItem(ligne, 0, cellule_nom)

            # 2. Quantité
            quantite = QSpinBox()
            quantite.setMinimum(1)
            quantite.setMaximum(produit.get("stock"))
            quantite.setValue(produit["quantite"])
            quantite.setFont(font)  # Appliquer la même police
            quantite.setStyleSheet(style_spinbox)
            quantite.setAlignment(Qt.AlignmentFlag.AlignCenter)
            quantite.setMinimumWidth(45)
            quantite.setMaximumWidth(55)

            quantite.valueChanged.connect(
                lambda valeur, index=ligne: self.modifier_quantite(index, valeur)
            )
            self.panier_table.setCellWidget(ligne, 1, quantite)

            if self.type_marche == "informel":
                prix_final = QSpinBox()
                
                prix_minimum = int(produit["prix_reduc"] * produit["quantite"])
                prix_final.setMinimum(prix_minimum)
                prix_final.setMaximum(999999999)

                # prix_final.setValue(int(produit["prix_final"] * produit["quantite"]))
                prix_final.setValue(int(produit["prix_final"]))
                prix_final.setFont(font)  # Appliquer la même police
                prix_final.setStyleSheet(style_doublespinbox)
                prix_final.setAlignment(Qt.AlignmentFlag.AlignCenter)
                prix_final.setMinimumWidth(90)
                prix_final.setMaximumWidth(120)

                prix_final.valueChanged.connect(
                    lambda valeur, index=ligne: self.modifier_prix_final(index, valeur)
                )
                self.panier_table.setCellWidget(ligne, 2, prix_final)

                # 4. Bouton Supprimer
                bouton = QPushButton()
                bouton.setIcon(icon_delete)
                bouton.setIconSize(QSize(14, 14))
                bouton.setFixedSize(30, 22)
                bouton.setFont(font)  # Appliquer la même police
                bouton.setStyleSheet(style_bouton_suppr)

                bouton.clicked.connect(
                    lambda _, index=ligne: self.retirer_du_panier(index)
                )

                widget_bouton = QWidget()
                layout_bouton = QHBoxLayout(widget_bouton)
                layout_bouton.addWidget(bouton)
                layout_bouton.setAlignment(Qt.AlignmentFlag.AlignCenter)
                layout_bouton.setContentsMargins(0, 0, 0, 0)
                
                self.panier_table.setCellWidget(ligne, 3, widget_bouton)
            else:
                # 3. Bouton Supprimer (pour marché formel)
                bouton = QPushButton()
                bouton.setIcon(icon_delete)
                bouton.setIconSize(QSize(14, 14))
                bouton.setFixedSize(30, 22)
                bouton.setFont(font)  # Appliquer la même police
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
        self.ui.client_location_text.setText('')
        self.client_name = ""
        self.client_phone = ""
        self.client_location = ""
    
    def modifier_quantite(self, index, valeur):
        """Modifie la quantité et met à jour dynamiquement le prix final"""
        self.panier[index]["quantite"] = valeur
        
        # Si le marché est informel, mettre à jour le prix final automatiquement
        if self.type_marche == "informel":
            # Le prix final devient le prix unitaire multiplié par la nouvelle quantité
            # (sauf si l'utilisateur a modifié manuellement le prix final)
            self.panier[index]["prix_final"] = self.panier[index]["prix_vente"] * valeur
        
        # Rafraîchir l'affichage du panier pour mettre à jour les prix finaux
        self.afficher_panier()
        self.calculer_total()
    
    def modifier_prix_final(self, index, valeur):
        """Modifie le prix final pour le marché informel"""
        # Le prix final est maintenant le total pour la quantité donnée
        self.panier[index]["prix_final"] = valeur / self.panier[index]["quantite"] if self.panier[index]["quantite"] > 0 else valeur
        self.calculer_total()
    
    def retirer_du_panier(self, index):
        self.panier.pop(index)   
        self.afficher_panier()
        self.calculer_total()
    
    def calculer_total(self):
        if self.type_marche == "informel":
            # total = sum(int(p["prix_final"] * p["quantite"]) for p in self.panier)
            total = sum(int(p["prix_final"]) for p in self.panier)
        else:
            total = sum(int(p["prix_vente"] * p["quantite"]) for p in self.panier)
        total_text = tr("total_label", "caisse").format(total=total)
        self.ui.panier_total_label.setText(total_text)

    def afficher_details(self, item):
        ligne = item.row()
        produit = self.data_affichee.iloc[ligne]

        nom = produit["Nom"]
        stock = produit["Quantite"]
        
        # Afficher le prix selon le type de marché
        if self.type_marche == "informel" and "Prix_reduc" in produit:
            prix = produit["Prix_reduc"]
        else:
            prix = produit["Prix_v"]
            
        description = produit["description"]

        name_label = tr("name_label", "caisse")
        quantity_label = tr("quantity_label", "caisse")
        price_label = tr("price_label", "caisse")

        self.ui.product_name.setText(name_label + str(nom))
        self.ui.product_quantite.setText(quantity_label + str(stock))
        self.ui.product_cell_price.setText(price_label + str(prix) + " FCFA")
        self.ui.desctiption_text.setText(str(description))

    def clear_detail(self):
        name_label = tr("name_label", "caisse")
        quantity_label = tr("quantity_label", "caisse")
        price_label = tr("price_label", "caisse")
        
        self.ui.product_name.setText(name_label)
        self.ui.product_quantite.setText(quantity_label)
        self.ui.product_cell_price.setText(price_label)
        self.ui.desctiption_text.setText('')

    def information_client(self, texte):
        self.client_name = texte.strip()
        return self.client_name

    def information_telephone(self, texte):
        self.client_phone = texte.strip()
        return self.client_phone

    def information_localisation(self, texte):
        self.client_location = texte.strip()
        return self.client_location

    def paiement(self):
        if len(self.panier) == 0:
            QMessageBox.warning(
                self, 
                tr("empty_cart_title", "caisse"), 
                tr("empty_cart_message", "caisse")
            )
            return

        modes_paiement = tr("payment_methods", "caisse")
        if isinstance(modes_paiement, str):
            # Si c'est une chaîne, la convertir en liste
            modes_paiement = [modes_paiement]
        
        mode_choisi, ok = QInputDialog.getItem(
            self,
            tr("payment_method_title", "caisse"),
            tr("payment_method_message", "caisse"),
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
        vendeur_nom = current_user.get("fullname") or current_user.get("username", tr("unknown_user", "caisse"))

        # Déterminer la colonne de prix à utiliser pour la facture
        colonne_prix_facture = "prix_final" if self.type_marche == "informel" else "prix_vente"

        # Créer le nom du client pour la facture (avec les informations disponibles)
        client_facture = self.client_name if self.client_name else tr("anonymous_client", "caisse")

        test.generer_facture_pdf(
            produits_vendus,
            chemin,
            client=client_facture,
            numero_facture=numero_facture,
            colonne_nom="nom",
            colonne_prix=colonne_prix_facture,
            colonne_quantite="quantite_vendue",
            vendeur=vendeur_nom
        )

        # 1. Enregistrement de la vente dans JSON
        self.enregistrer_vente_json(numero_facture, mode_choisi, current_user)
        self.mettre_a_jour_dashboard_json()

        # 2. Déduction des quantités vendues dans le fichier Excel de la boutique
        succes_stock, msg_stock = test_boutique.deduire_stock_boutique(self.panier)
        if not succes_stock:
            warning_msg = tr("stock_warning", "caisse").format(message=msg_stock)
            print(warning_msg)

        # 3. Synchronisation de la vue Boutique et Caisse si les contrôleurs existent
        if hasattr(self, 'boutique_controller') and self.boutique_controller:
            self.boutique_controller.load_data()
            self.boutique_controller.filter_products()

        success_message = tr("payment_success_message", "caisse").format(mode=mode_choisi)
        QMessageBox.information(
            self, 
            tr("payment_success_title", "caisse"), 
            success_message
        )
        self.clear_detail()
        self.vider_panier()
        self.load()

    def enregistrer_vente_json(self, id_vente, mode_paiement, user_info):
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
            
            # Utiliser le prix final pour le marché informel, prix de vente pour le formel
            if self.type_marche == "informel":
                prix_vente = p.get("prix_final", p.get("prix_vente", 0.0))
            else:
                prix_vente = p.get("prix_vente", 0.0)
                
            prix_achat = p.get("prix_achat", 0.0)
            
            total_article = prix_vente * qte
            benefice_article = (prix_vente - prix_achat) * qte
            
            total_vente += total_article
            benefice_total += benefice_article

            articles_avec_benefice.append({
                "nom": p.get("nom", tr("unknown_user", "caisse")),
                "prix_vente": prix_vente,
                "prix_achat": prix_achat,
                "quantite": qte,
                "benefice": benefice_article
            })

        nouvelle_vente = {
            "id_vente": id_vente,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "client": {
                "nom": self.client_name if self.client_name else "",
                "telephone": self.client_phone if self.client_phone else "",
                "localisation": self.client_location if self.client_location else ""
            },
            "vendeur": {
                "id": user_info.get("id"),
                "fullname": user_info.get("fullname"),
                "username": user_info.get("username"),
                "role": user_info.get("role")
            },
            "mode_paiement": mode_paiement,
            "type_marche": self.type_marche,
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