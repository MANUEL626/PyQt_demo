from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QTableWidget, QTableWidgetItem, QLineEdit, QLabel,
                             QMessageBox, QDialog, QFormLayout, QTextEdit, QDateEdit,
                             QComboBox, QHeaderView, QGroupBox, QSpinBox)
from PySide6.QtCore import Qt, Signal, QDate
from PySide6.QtGui import QFont
from datetime import date
from typing import List, Optional
from .controller import FilmController
from .model import Film
from ..realisateur.controller import RealisateurController
from ..realisateur.model import Realisateur

class FilmDialog(QDialog):
    """Dialogue pour créer/modifier un film"""
    
    def __init__(self, parent=None, film: Optional[Film] = None, realisateur_controller: Optional[RealisateurController] = None):
        super().__init__(parent)
        self.film = film
        self.realisateur_controller = realisateur_controller
        self.setWindowTitle("Modifier le film" if film else "Nouveau film")
        self.setModal(True)
        self.resize(500, 400)
        self.setup_ui()
        
        if film:
            self.load_film_data()
    
    def setup_ui(self):
        layout = QVBoxLayout()
        
        # Formulaire
        form_layout = QFormLayout()
        
        self.titre_edit = QLineEdit()
        
        self.realisateur_combo = QComboBox()
        self.realisateur_combo.setEditable(False)
        
        self.duree_spinbox = QSpinBox()
        self.duree_spinbox.setRange(1, 600)
        self.duree_spinbox.setSuffix(" minutes")
        
        self.genre_edit = QLineEdit()
        self.synopsis_edit = QTextEdit()
        self.synopsis_edit.setMaximumHeight(80)
        
        self.date_sortie_edit = QDateEdit()
        self.date_sortie_edit.setDate(QDate.currentDate())
        self.date_sortie_edit.setCalendarPopup(True)
        
        form_layout.addRow("Titre *:", self.titre_edit)
        form_layout.addRow("Réalisateur *:", self.realisateur_combo)
        form_layout.addRow("Durée:", self.duree_spinbox)
        form_layout.addRow("Genre:", self.genre_edit)
        form_layout.addRow("Synopsis:", self.synopsis_edit)
        form_layout.addRow("Date de sortie:", self.date_sortie_edit)
        
        layout.addLayout(form_layout)
        
        # Charger les réalisateurs
        self.load_realisateurs()
        
        # Boutons
        button_layout = QHBoxLayout()
        self.save_button = QPushButton("Enregistrer")
        self.cancel_button = QPushButton("Annuler")
        
        self.save_button.clicked.connect(self.accept)
        self.cancel_button.clicked.connect(self.reject)
        
        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.cancel_button)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
    
    def load_realisateurs(self):
        """Charger la liste des réalisateurs"""
        if self.realisateur_controller:
            realisateurs = self.realisateur_controller.get_all_realisateurs()
            self.realisateur_combo.clear()
            for realisateur in realisateurs:
                self.realisateur_combo.addItem(
                    f"{realisateur.nom_complet} (ID: {realisateur.id})", 
                    realisateur.id
                )
    
    def load_film_data(self):
        """Charger les données du film dans le formulaire"""
        if self.film:
            self.titre_edit.setText(self.film.titre)
            
            # Sélectionner le réalisateur
            for i in range(self.realisateur_combo.count()):
                if self.realisateur_combo.itemData(i) == self.film.realisateur_id:
                    self.realisateur_combo.setCurrentIndex(i)
                    break
            
            if self.film.duree_minutes:
                self.duree_spinbox.setValue(self.film.duree_minutes)
            
            self.genre_edit.setText(self.film.genre or "")
            self.synopsis_edit.setPlainText(self.film.synopsis or "")
            
            if self.film.date_sortie:
                self.date_sortie_edit.setDate(QDate.fromString(
                    self.film.date_sortie.strftime("%Y-%m-%d"), "yyyy-MM-dd"
                ))
    
    def get_film_data(self):
        """Récupérer les données du formulaire"""
        titre = self.titre_edit.text().strip()
        
        if not titre:
            raise ValueError("Le titre est obligatoire")
        
        realisateur_id = self.realisateur_combo.currentData()
        if not realisateur_id:
            raise ValueError("Veuillez sélectionner un réalisateur")
        
        date_sortie = None
        if self.date_sortie_edit.date() != QDate.currentDate():
            date_sortie = self.date_sortie_edit.date().toPython()
        
        return {
            'titre': titre,
            'realisateur_id': realisateur_id,
            'duree_minutes': self.duree_spinbox.value() if self.duree_spinbox.value() > 0 else None,
            'genre': self.genre_edit.text().strip() or None,
            'synopsis': self.synopsis_edit.toPlainText().strip() or None,
            'date_sortie': date_sortie
        }

class FilmView(QWidget):
    """Vue principale pour la gestion des films"""
    
    # Signaux
    film_selected = Signal(int)
    
    def __init__(self, controller: FilmController, realisateur_controller: RealisateurController):
        super().__init__()
        self.controller = controller
        self.realisateur_controller = realisateur_controller
        self.setup_ui()
        self.refresh_data()
    
    def setup_ui(self):
        layout = QVBoxLayout()
        
        # Titre
        title_label = QLabel("Gestion des Films")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        layout.addWidget(title_label)
        
        # Barre d'outils
        toolbar_layout = QHBoxLayout()
        
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Rechercher un film...")
        self.search_edit.textChanged.connect(self.search_films)
        
        self.add_button = QPushButton("Ajouter")
        self.edit_button = QPushButton("Modifier")
        self.delete_button = QPushButton("Supprimer")
        self.refresh_button = QPushButton("Actualiser")
        
        self.add_button.clicked.connect(self.add_film)
        self.edit_button.clicked.connect(self.edit_film)
        self.delete_button.clicked.connect(self.delete_film)
        self.refresh_button.clicked.connect(self.refresh_data)
        
        toolbar_layout.addWidget(QLabel("Recherche:"))
        toolbar_layout.addWidget(self.search_edit)
        toolbar_layout.addStretch()
        toolbar_layout.addWidget(self.add_button)
        toolbar_layout.addWidget(self.edit_button)
        toolbar_layout.addWidget(self.delete_button)
        toolbar_layout.addWidget(self.refresh_button)
        
        layout.addLayout(toolbar_layout)
        
        # Table des films
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels([
            "ID", "Titre", "Réalisateur", "Durée", "Genre"
        ])
        
        # Ajuster la largeur des colonnes
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        
        self.table.itemSelectionChanged.connect(self.on_selection_changed)
        self.table.itemDoubleClicked.connect(self.edit_film)
        
        layout.addWidget(self.table)
        
        # Détails du film sélectionné
        details_group = QGroupBox("Détails")
        details_layout = QVBoxLayout()
        
        self.details_label = QLabel("Sélectionnez un film pour voir ses détails")
        self.details_label.setWordWrap(True)
        self.details_label.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        details_layout.addWidget(self.details_label)
        details_group.setLayout(details_layout)
        
        layout.addWidget(details_group)
        
        self.setLayout(layout)
    
    def refresh_data(self):
        """Actualiser les données de la table"""
        films = self.controller.get_all_films()
        self.populate_table(films)
        self.on_selection_changed()
    
    def populate_table(self, films: List[Film]):
        """Peupler la table avec les films"""
        self.table.setRowCount(len(films))
        
        for row, film in enumerate(films):
            self.table.setItem(row, 0, QTableWidgetItem(str(film.id)))
            self.table.setItem(row, 1, QTableWidgetItem(film.titre))
            self.table.setItem(row, 2, QTableWidgetItem(film.realisateur.nom_complet if film.realisateur else ""))
            self.table.setItem(row, 3, QTableWidgetItem(film.duree_formatee))
            self.table.setItem(row, 4, QTableWidgetItem(film.genre or ""))
    
    def search_films(self):
        """Rechercher des films"""
        search_term = self.search_edit.text().strip()
        
        if not search_term:
            self.refresh_data()
            return
        
        films = self.controller.search_films(search_term)
        self.populate_table(films)
    
    def on_selection_changed(self):
        """Gérer le changement de sélection"""
        current_row = self.table.currentRow()
        
        if current_row >= 0:
            film_id = int(self.table.item(current_row, 0).text())
            film = self.controller.get_film_by_id(film_id)
            
            if film:
                details = f"""
<b>Titre:</b> {film.titre}<br>
<b>Réalisateur:</b> {film.realisateur.nom_complet if film.realisateur else 'Non spécifié'}<br>
<b>Durée:</b> {film.duree_formatee}<br>
<b>Genre:</b> {film.genre or 'Non spécifié'}<br>
<b>Date de sortie:</b> {film.date_sortie.strftime('%d/%m/%Y') if film.date_sortie else 'Non spécifiée'}<br>
<b>Synopsis:</b><br>
{film.synopsis or 'Aucun synopsis disponible'}
                """
                self.details_label.setText(details)
                self.film_selected.emit(film_id)
        else:
            self.details_label.setText("Sélectionnez un film pour voir ses détails")
    
    def add_film(self):
        """Ajouter un nouveau film"""
        dialog = FilmDialog(self, realisateur_controller=self.realisateur_controller)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            try:
                data = dialog.get_film_data()
                film = self.controller.create_film(**data)
                if film:
                    self.refresh_data()
                    QMessageBox.information(self, "Succès", "Film ajouté avec succès!")
                else:
                    QMessageBox.critical(self, "Erreur", "Erreur lors de la création du film")
            except ValueError as e:
                QMessageBox.warning(self, "Erreur", str(e))
            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"Erreur lors de l'ajout: {str(e)}")
    
    def edit_film(self):
        """Modifier le film sélectionné"""
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Attention", "Veuillez sélectionner un film à modifier")
            return
        
        film_id = int(self.table.item(current_row, 0).text())
        film = self.controller.get_film_by_id(film_id)
        
        if not film:
            QMessageBox.critical(self, "Erreur", "Film introuvable")
            return
        
        dialog = FilmDialog(self, film, self.realisateur_controller)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            try:
                data = dialog.get_film_data()
                updated_film = self.controller.update_film(film_id, **data)
                if updated_film:
                    self.refresh_data()
                    QMessageBox.information(self, "Succès", "Film modifié avec succès!")
                else:
                    QMessageBox.critical(self, "Erreur", "Erreur lors de la modification du film")
            except ValueError as e:
                QMessageBox.warning(self, "Erreur", str(e))
            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"Erreur lors de la modification: {str(e)}")
    
    def delete_film(self):
        """Supprimer le film sélectionné"""
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Attention", "Veuillez sélectionner un film à supprimer")
            return
        
        film_id = int(self.table.item(current_row, 0).text())
        film = self.controller.get_film_by_id(film_id)
        
        if not film:
            QMessageBox.critical(self, "Erreur", "Film introuvable")
            return
        
        reply = QMessageBox.question(
            self, "Confirmation", 
            f"Êtes-vous sûr de vouloir supprimer le film '{film.titre}' ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                self.controller.delete_film(film_id)
                self.refresh_data()
                QMessageBox.information(self, "Succès", "Film supprimé avec succès!")
            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"Erreur lors de la suppression: {str(e)}")
