from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel, 
    QComboBox, QRadioButton, QLineEdit, QCheckBox, QPushButton, 
    QScrollArea, QFrame, QButtonGroup
)
from settings.translation_manager import TranslationManager, tr


class PageSettings(QWidget):
    # Signal émis quand la langue change
    language_changed = Signal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.controller = None
        self.translation_manager = TranslationManager()
        self.setup_ui()
        self.retranslate_ui()
    
    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        font = self.font()
        font.setPointSize(18)
        self.setFont(font)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Scroll Area pour gérer tous les groupes sur petits écrans
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        
        container = QWidget()
        self.layout_container = QVBoxLayout(container)
        self.layout_container.setSpacing(15)
        
        # Titre principal
        self.lbl_title = QLabel()
        self.lbl_title.setStyleSheet("font-size: 30px; font-weight: bold; color: #ffffff;")
        self.layout_container.addWidget(self.lbl_title)
        
        # Groupe Général (Langue & Thème)
        self.group_general = QGroupBox()
        self.group_general.setStyleSheet(self._group_style())
        layout_gen = QVBoxLayout(self.group_general)
        
        # Langue
        row_lang = QHBoxLayout()
        self.lbl_language = QLabel()
        row_lang.addWidget(self.lbl_language)
        
        self.combo_langue = QComboBox()
        # Ajouter les langues disponibles avec leurs noms natifs
        self.combo_langue.addItem("🇫🇷 Français", "fr")
        self.combo_langue.addItem("🇬🇧 English", "en")
        row_lang.addWidget(self.combo_langue)
        layout_gen.addLayout(row_lang)
        
        # Thème
        row_theme = QHBoxLayout()
        self.lbl_theme = QLabel()
        # row_theme.addWidget(self.lbl_theme)
        
        self.combo_theme = QComboBox()
        # self.combo_theme.addItem("", "dark")
        # self.combo_theme.addItem("", "light")
        # row_theme.addWidget(self.combo_theme)
        # layout_gen.addLayout(row_theme)
        
        self.layout_container.addWidget(self.group_general)
        
        # --- 2. Groupe Type de Marché ---
        self.group_marche = QGroupBox()
        self.group_marche.setStyleSheet(self._group_style())
        layout_marche = QVBoxLayout(self.group_marche)
        
        self.radio_formel = QRadioButton()
        self.lbl_formel_desc = QLabel()
        self.lbl_formel_desc.setStyleSheet("color: #888; font-size: 16px;")
        
        self.radio_informel = QRadioButton()
        self.lbl_informel_desc = QLabel()
        self.lbl_informel_desc.setStyleSheet("color: #888; font-size: 16px;")
        
        self.btngroup_marche = QButtonGroup(self)
        self.btngroup_marche.addButton(self.radio_formel)
        self.btngroup_marche.addButton(self.radio_informel)
        
        layout_marche.addWidget(self.radio_formel)
        layout_marche.addWidget(self.lbl_formel_desc)
        layout_marche.addWidget(self.radio_informel)
        layout_marche.addWidget(self.lbl_informel_desc)
        
        self.layout_container.addWidget(self.group_marche)
        
        # --- 3. Groupe Entreprise ---
        self.group_entreprise = QGroupBox()
        self.group_entreprise.setStyleSheet(self._group_style())
        layout_ent = QVBoxLayout(self.group_entreprise)
        
        row_nom = QHBoxLayout()
        self.lbl_company_name = QLabel()
        row_nom.addWidget(self.lbl_company_name)
        self.txt_nom_entreprise = QLineEdit()
        row_nom.addWidget(self.txt_nom_entreprise)
        layout_ent.addLayout(row_nom)
        
        row_logo = QHBoxLayout()
        self.lbl_logo = QLabel()
        row_logo.addWidget(self.lbl_logo)
        self.lbl_logo_path = QLabel()
        self.lbl_logo_path.setStyleSheet("color: #aaa;")
        self.btn_parcourir_logo = QPushButton()
        row_logo.addWidget(self.lbl_logo_path, stretch=1)
        row_logo.addWidget(self.btn_parcourir_logo)
        layout_ent.addLayout(row_logo)
        
        self.layout_container.addWidget(self.group_entreprise)
        
        # --- 4. Groupe Ventes & Retours ---
        self.group_retours = QGroupBox()
        self.group_retours.setStyleSheet(self._group_style())
        layout_ret = QVBoxLayout(self.group_retours)
        
        self.chk_retour_vente = QCheckBox()
        layout_ret.addWidget(self.chk_retour_vente)
        
        self.layout_container.addWidget(self.group_retours)
        
        # --- 5. Groupe Format des Factures ---
        self.group_facture = QGroupBox()
        self.group_facture.setStyleSheet(self._group_style())
        layout_fac = QVBoxLayout(self.group_facture)
        
        self.chk_fac_logo = QCheckBox()
        self.chk_fac_vendeur = QCheckBox()
        self.chk_fac_adresse = QCheckBox()
        
        row_pied = QHBoxLayout()
        self.lbl_footer = QLabel()
        row_pied.addWidget(self.lbl_footer)
        self.txt_fac_pied_page = QLineEdit()
        row_pied.addWidget(self.txt_fac_pied_page)
        
        layout_fac.addWidget(self.chk_fac_logo)
        layout_fac.addWidget(self.chk_fac_vendeur)
        layout_fac.addWidget(self.chk_fac_adresse)
        layout_fac.addLayout(row_pied)
        
        self.layout_container.addWidget(self.group_facture)
        
        # --- Bouton de Sauvegarde ---
        self.btn_enregistrer = QPushButton()
        self.btn_enregistrer.setFixedHeight(40)
        self.btn_enregistrer.setStyleSheet("""
            QPushButton {
                background-color: #087fc9; color: white; 
                font-weight: bold; border-radius: 6px; font-size: 16px;
            }
            QPushButton:hover { background-color: #0665a1; }
        """)
        self.layout_container.addWidget(self.btn_enregistrer)
        
        scroll.setWidget(container)
        main_layout.addWidget(scroll)
        
        # Connecter le changement de langue
        self.combo_langue.currentIndexChanged.connect(self._on_language_changed)
    
    def retranslate_ui(self):
        """Met à jour tous les textes de l'interface selon la langue actuelle."""
        # Titre
        self.lbl_title.setText(tr("title", "settings"))
        
        # Groupe Général
        self.group_general.setTitle(tr("general", "settings"))
        self.lbl_language.setText(tr("language", "settings"))
        self.lbl_theme.setText(tr("theme", "settings"))
        
        # Mettre à jour les thèmes
        self.combo_theme.setItemText(0, tr("dark", "settings"))
        self.combo_theme.setItemText(1, tr("light", "settings"))
        
        # Groupe Type de Marché
        self.group_marche.setTitle(tr("market_type", "settings"))
        self.radio_formel.setText(tr("formal_market", "settings"))
        self.lbl_formel_desc.setText(tr("formal_desc", "settings"))
        self.radio_informel.setText(tr("informal_market", "settings"))
        self.lbl_informel_desc.setText(tr("informal_desc", "settings"))
        
        # Groupe Entreprise
        self.group_entreprise.setTitle(tr("company_identity", "settings"))
        self.lbl_company_name.setText(tr("company_name", "settings"))
        self.lbl_logo.setText(tr("logo", "settings"))
        self.btn_parcourir_logo.setText(tr("browse", "settings"))
        
        # Vérifier si le logo path est vide
        if not self.lbl_logo_path.text() or self.lbl_logo_path.text() == tr("no_logo", "settings"):
            self.lbl_logo_path.setText(tr("no_logo", "settings"))
        
        # Groupe Ventes & Retours
        self.group_retours.setTitle(tr("sales_policy", "settings"))
        self.chk_retour_vente.setText(tr("allow_returns", "settings"))
        
        # Groupe Format des Factures
        self.group_facture.setTitle(tr("invoice_config", "settings"))
        self.chk_fac_logo.setText(tr("show_logo", "settings"))
        self.chk_fac_vendeur.setText(tr("show_seller", "settings"))
        self.chk_fac_adresse.setText(tr("show_address", "settings"))
        self.lbl_footer.setText(tr("footer_message", "settings"))
        
        # Bouton de sauvegarde
        self.btn_enregistrer.setText(tr("save", "settings"))
    
    def _on_language_changed(self, index):
        """Gère le changement de langue dans la combo box."""
        if index >= 0:
            language_code = self.combo_langue.itemData(index)
            if self.translation_manager.set_language(language_code):
                self.retranslate_ui()
                self.language_changed.emit(language_code)
    
    def _group_style(self):
        return """
            QGroupBox {
                color: #087fc9;
                font-weight: bold;
                font-size: 15px;
                border: 1px solid #333333;
                border-radius: 8px;
                margin-top: 12px;
                padding-top: 20px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 8px;
            }
            QLabel, QCheckBox, QRadioButton { 
                color: #ffffff; 
                font-size: 14px;
            }
            QCheckBox::indicator, QRadioButton::indicator {
                width: 18px;
                height: 18px;
            }
            QLineEdit, QComboBox {
                background-color: #252525;
                color: #ffffff;
                border: 1px solid #414141;
                border-radius: 6px;
                padding: 8px;
                font-size: 14px;
                min-height: 25px;
            }
            QPushButton {
                font-size: 14px;
                padding: 6px 12px;
            }
        """