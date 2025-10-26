"""
Application principale PyQt pour la gestion des films et réalisateurs
Architecture MVC avec SQLAlchemy et PostgreSQL
"""
import sys
import os
from PySide6.QtWidgets import (QApplication, QMainWindow, QTabWidget, QWidget, 
                             QVBoxLayout, QHBoxLayout, QPushButton, QLabel, 
                             QMessageBox, QStatusBar)
from PySide6.QtCore import Qt
from PySide6.QtGui import QAction

# Ajouter le répertoire features au path
sys.path.append(os.path.join(os.path.dirname(__file__), 'features'))

from database import SessionLocal, create_tables
from features.realisateur.controller import RealisateurController
from features.realisateur.view import RealisateurView
from features.Film.controller import FilmController
from features.Film.view import FilmView

class MainWindow(QMainWindow):
    """Fenêtre principale de l'application"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Gestionnaire de Films et Réalisateurs")
        self.setGeometry(100, 100, 1200, 800)
        
        # Initialiser la base de données
        self.db = SessionLocal()
        self.film_controller = FilmController(self.db)
        self.realisateur_controller = RealisateurController(self.db)
        
        self.setup_ui()
        self.setup_menu()
        self.setup_status_bar()
    
    def setup_ui(self):
        """Configurer l'interface utilisateur"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout()
        
        # Onglets principaux
        self.tab_widget = QTabWidget()
        
        # Onglet Réalisateurs
        self.realisateur_view = RealisateurView(self.realisateur_controller)
        self.tab_widget.addTab(self.realisateur_view, "Réalisateurs")
        
        # Onglet Films
        self.film_view = FilmView(self.film_controller, self.realisateur_controller)
        self.tab_widget.addTab(self.film_view, "Films")
        
        layout.addWidget(self.tab_widget)
        central_widget.setLayout(layout)
        
        # Connecter les signaux
        self.realisateur_view.realisateur_selected.connect(self.on_realisateur_selected)
        self.film_view.film_selected.connect(self.on_film_selected)
    
    def setup_menu(self):
        """Configurer le menu"""
        menubar = self.menuBar()
        
        # Menu Fichier
        file_menu = menubar.addMenu("Fichier")
        
        refresh_action = QAction("Actualiser", self)
        refresh_action.setShortcut("F5")
        refresh_action.triggered.connect(self.refresh_all)
        file_menu.addAction(refresh_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("Quitter", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
    
    def setup_status_bar(self):
        """Configurer la barre de statut"""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Prêt")
    
    def refresh_all(self):
        """Actualiser toutes les vues"""
        self.realisateur_view.refresh_data()
        self.film_view.refresh_data()
        self.status_bar.showMessage("Données actualisées", 2000)
    
    def on_realisateur_selected(self, realisateur_id):
        """Gérer la sélection d'un réalisateur"""
        self.status_bar.showMessage(f"Réalisateur sélectionné: ID {realisateur_id}", 2000)
    
    def on_film_selected(self, film_id):
        """Gérer la sélection d'un film"""
        self.status_bar.showMessage(f"Film sélectionné: ID {film_id}", 2000)
    
    def closeEvent(self, event):
        """Gérer la fermeture de l'application"""
        reply = QMessageBox.question(
            self, "Confirmation", 
            "Êtes-vous sûr de vouloir quitter l'application ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.db.close()
            event.accept()
        else:
            event.ignore()

def main():
    """Fonction principale"""
    app = QApplication(sys.argv)
    
    # Style moderne
    app.setStyle('Fusion')
    
    # Créer les tables si elles n'existent pas
    try:
        create_tables()
        print("✓ Base de données initialisée avec succès")
    except Exception as e:
        print(f"⚠ Erreur lors de l'initialisation de la base de données: {e}")
        # Vous pouvez choisir de continuer ou d'afficher une erreur

    # Créer et afficher la fenêtre principale
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())

if __name__ == '__main__':
    main()
