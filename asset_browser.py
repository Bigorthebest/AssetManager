#Pyside6
from PySide6.QtWidgets import QMainWindow
from PySide6.QtWidgets import QApplication, QMainWindow, QWidget, QHBoxLayout, QListWidget, QVBoxLayout, QPushButton, QMenu, QInputDialog
from PySide6.QtGui import QIcon
from PySide6.QtCore import Qt
#Fonction customs
from lists_function import get_project_kinds, get_kind_categories, get_category_assets, get_asset_files
from file_creator import create_folder
from create_asset import create_file_path
#Autre bibliothéque 
import sys
import subprocess
from copykitten import copy
from os import startfile

PROJECT_PATH = "D:\\Python PROJ\\_Exemple_projet"

class AssetBrowserApp : 
    def __init__(self, project_path):
        print("Activation de l'assets Browser")

        self.app = QApplication()
        self.project_path = project_path.rstrip("/\\")

        #Fenetre mère 
        self.fenetre_principale = QMainWindow()
        self.fenetre_principale.resize(1024,468)
        self.fenetre_principale.setWindowTitle("Assets Browser")
        self.fenetre_principale.setWindowIcon(QIcon(".\\icon\\Floral.ico"))

        #Widget principale 
        self.widget_principale = QWidget()

        #Layout principale (on empile tout)
        self.layout_principale = QVBoxLayout()
        self.widget_principale.setLayout(self.layout_principale)

        #Widget Navigateur
        self.widgets_browser = QWidget()

        #Layout horizontal 
        self.layout_browser = QHBoxLayout()
        self.widgets_browser.setLayout(self.layout_browser)

        #Listes 
        self.kind_list = QListWidget()
        self.category_list = QListWidget()
        self.assets_list = QListWidget()
        self.file_list = QListWidget()
        self.layout_browser.addWidget(self.kind_list)
        self.layout_browser.addWidget(self.category_list)
        self.layout_browser.addWidget(self.assets_list)
        self.layout_browser.addWidget(self.file_list)

        #Connections
        self.kind_list.itemSelectionChanged.connect(self.quandCliqueSurKind)
        self.category_list.itemSelectionChanged.connect(self.quandCliqueSurCategorie)
        self.assets_list.itemSelectionChanged.connect(self.quandCliqueSurAsset)
        self.file_list.itemSelectionChanged.connect(self.quand_on_appuie_sur_open)
        #Connections des sous menues. 
        self.kind_list.customContextMenuRequested.connect(self.quand_on_invoque_menu_kind)
        self.category_list.customContextMenuRequested.connect(self.quand_on_invoque_menu_category)
        self.assets_list.customContextMenuRequested.connect(self.quand_on_invoque_menu_assets)
        self.file_list.customContextMenuRequested.connect(self.quand_on_invoque_menu_file)
        #Connecter le menu de contexte custom 
        self.kind_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.category_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.assets_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.file_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)

        #Definition de la barre d'outils 
        self.open_button = QPushButton("Open")
        self.open_button.clicked.connect(self.quand_on_appuie_sur_open)

        self.copy_path_button = QPushButton("Copy Path")
        self.copy_path_button.clicked.connect(self.quand_on_appuie_sur_copy_path)

        self.layout_principale.addWidget(self.widgets_browser)
        self.layout_principale.addWidget(self.open_button)
        self.layout_principale.addWidget(self.copy_path_button)

        self.fenetre_principale.setCentralWidget(self.widget_principale)

    def __del__(self):
        print("Merc d'avoir utilisé l'assets browser")

    def afficher_fenetre(self):
        self.refresh_kind_list()
        self.fenetre_principale.show()

    def refresh_kind_list(self): 
        self.kind_list.clear()
        kinds = get_project_kinds(self.project_path)
        self.kind_list.addItems(kinds)

    def refresh_categories_list(self):
        self.category_list.clear()
        selecteds_kind_items = self.kind_list.selectedItems()
        if selecteds_kind_items :
            selected_kind_name = selecteds_kind_items[0].text()
            categories = get_kind_categories(self.project_path,selected_kind_name)
            self.category_list.addItems(categories)

    def refresh_assets_list(self): 
        self.assets_list.clear()
        selected_kind_items = self.kind_list.selectedItems()
        selected_category_items = self.category_list.selectedItems()
        if selected_category_items and selected_kind_items:
            selected_kind_name = selected_kind_items[0].text()
            selected_category_name = selected_category_items[0].text()
            assets = get_category_assets(self.project_path,selected_kind_name,selected_category_name)
            self.assets_list.addItems(assets)

    def refresh_files_list(self): 
        self.file_list.clear()
        selected_kind_items = self.kind_list.selectedItems()
        selected_category_items = self.category_list.selectedItems()
        selected_assets_items = self.assets_list.selectedItems()
        if selected_kind_items and selected_category_items and selected_assets_items :
            selected_kind_name = selected_kind_items[0].text()
            selected_category_name = selected_category_items[0].text()
            selected_assets_name = selected_assets_items[0].text()
            files = get_asset_files(self.project_path,selected_kind_name,selected_category_name,selected_assets_name)
            self.file_list.addItems(files)

    def quandCliqueSurKind(self): 
        self.category_list.clear()
        self.refresh_categories_list()
        self.assets_list.clear()
        self.refresh_assets_list()
        self.file_list.clear()
        self.refresh_files_list()

    def quandCliqueSurCategorie(self): 
        self.assets_list.clear()
        self.refresh_assets_list()
        self.file_list.clear()
        self.refresh_files_list()

    def quandCliqueSurAsset(self): 
        self.file_list.clear()
        self.refresh_files_list()

    def quandCliqueSurFile(self): 
        pass 

    def get_selected_path(self):
        # Fonction qui va assembler un chemin en fonction des différents éléments
        # sélectionnés dans l'interface, de gauche à droite.
        # NOTE: La construction s'arrête dès qu'une liste n'a aucun élément sélectionné.
        path = ""
        
        selected_kinds_items = self.kind_list.selectedItems()
        if selected_kinds_items:
            selected_kind_name = selected_kinds_items[0].text()
            path = selected_kind_name

            selected_category_items = self.category_list.selectedItems()
            if selected_category_items:
                selected_category_name = selected_category_items[0].text()
                path = path + "/" + selected_category_name

                selected_asset_items = self.assets_list.selectedItems()

                if selected_asset_items:
                    selected_asset_name = selected_asset_items[0].text()

                    path = path + "/" + selected_asset_name

                    selected_file_items = self.file_list.selectedItems()
                    if selected_file_items:
                        selected_file_name = selected_file_items[0].text()
                        path = path + "/" + selected_file_name

        return path

    #Fonctions pour la barre d'outils
    def quand_on_appuie_sur_copy_path(self):
        path = self.get_selected_path()

        if path:
            full_path = self.project_path + "/" + path
            copy(full_path)

    def quand_on_appuie_sur_open(self):
        path = self.get_selected_path()
        
        if path:
            # Le chemin renvoyé par get_selected_path est un chemin relatif à la racine du projet.
            # On recompose donc un chemin complet en lui concaténant le chemin complet du projet.
            full_path = self.project_path + "/" + path

            # Ouverture du fichier en fonction du système d'exploitation
            # Code volé de https://stackoverflow.com/a/1795849
            if sys.platform == 'win32':
                # Windows
                # process = subprocess.Popen(['start', full_path], shell=True)
                startfile(full_path)
                #Je préfére startfile qui me démarre vraiment blender, Popen m'ouvre un terminal

            elif sys.platform == 'darwin':
                # macOS
                subprocess.Popen(['open', full_path])

            else:
                # Le reste (probablement Linux)
                try:
                    subprocess.Popen(['xdg-open', full_path])
                except OSError:
                    # er, think of something else to try
                    # xdg-open *should* be supported by recent Gnome, KDE, Xfce
                    print("I can't open the selected path bro....")

    #Fonctions des menus customs 
    def quand_on_invoque_menu_kind(self,position_souris):
        position_souris_global = self.kind_list.mapToGlobal(position_souris)
        menu = QMenu()
        menu.addAction("Nouveau dossier",self.quand_on_clique_sur_nouveau_kind)
        menu.exec(position_souris_global)

    def quand_on_invoque_menu_category(self,position_souris):
        position_souris_global = self.category_list.mapToGlobal(position_souris)
        menu = QMenu()
        menu.addAction("Nouveau dossier",self.quand_on_clique_sur_nouveau_category)
        menu.exec(position_souris_global)

    def quand_on_invoque_menu_assets(self,position_souris):
        position_souris_global = self.assets_list.mapToGlobal(position_souris)
        menu = QMenu()
        menu.addAction("Nouveau dossier",self.quand_on_clique_sur_nouveau_assets)
        menu.exec(position_souris_global)

    def quand_on_invoque_menu_file(self,position_souris):
        position_souris_global = self.file_list.mapToGlobal(position_souris)
        menu = QMenu()
        menu.addAction("Nouveau fichier",self.quand_on_clique_sur_nouveau_file)
        menu.exec(position_souris_global)

    def quand_on_clique_sur_nouveau_kind(self):
        nom_nouveau_kind = QInputDialog.getText(self.widget_principale, "Créer nouveau dossier kind", "Nom du dossier kind")
        create_folder(self.project_path +"\\"+ nom_nouveau_kind[0])
        self.refresh_kind_list()

    def quand_on_clique_sur_nouveau_category(self):
        nouveau_nom_category = QInputDialog.getText(self.widget_principale, "Créer nouveau dossier category", "Nom du dossier category")[0]
        selected_kinds_items = self.kind_list.selectedItems()
        selected_kind_name = selected_kinds_items[0].text()
        create_folder(self.project_path + "\\" + selected_kind_name + "\\" + nouveau_nom_category)
        self.refresh_categories_list()

    def quand_on_clique_sur_nouveau_assets(self):
        nouveau_nom_assets = QInputDialog.getText(self.widget_principale, "Créer nouveau dossier asset", "Nom du dossier d'asset")[0]
        selected_kinds_items = self.kind_list.selectedItems()
        selected_kind_name = selected_kinds_items[0].text()
        selected_category_items = self.category_list.selectedItems()
        selected_category_name = selected_category_items[0].text()
        create_folder(self.project_path + "\\" + selected_kind_name + "\\" + selected_category_name + "\\" + nouveau_nom_assets)
        self.refresh_assets_list()

    def quand_on_clique_sur_nouveau_file(self):
        nouveau_nom_file = QInputDialog.getText(self.widget_principale, "Créer nouveau fichier", "Nom du fichier")[0]
        nouveau_nom = nouveau_nom_file[:nouveau_nom_file.find(".")]
        extension = nouveau_nom_file[nouveau_nom_file.rfind(".") +1 :]
        selected_kinds_items = self.kind_list.selectedItems()
        selected_kind_name = selected_kinds_items[0].text()
        selected_category_items = self.category_list.selectedItems()
        selected_category_name = selected_category_items[0].text()
        selected_asset_items = self.assets_list.selectedItems()
        selected_asset_name = selected_asset_items[0].text()
        create_file_path(self.project_path,nouveau_nom,selected_kind_name,selected_category_name,selected_asset_name,extension)
        self.refresh_files_list()

    
asset_browser_app = AssetBrowserApp(PROJECT_PATH)
asset_browser_app.afficher_fenetre()
asset_browser_app.app.exec()