"""
Vue PyQt pour la gestion des réalisateurs
"""
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QTableWidget, QTableWidgetItem, QLineEdit, QLabel,
                             QMessageBox, QDialog, QFormLayout, QTextEdit, QDateEdit,
                             QComboBox, QHeaderView, QSplitter, QGroupBox)
from PySide6.QtCore import Qt, Signal, QDate
from PySide6.QtGui import QFont
from datetime import datetime
from typing import List, Optional
from .controller import RealisateurController
from .model import Realisateur

class RealisateurDialog(QDialog):
    """Dialogue pour créer/modifier un réalisateur"""
    
    def __init__(self, parent=None, realisateur: Optional[Realisateur] = None):
        super().__init__(parent)
        self.realisateur = realisateur
        self.setWindowTitle("Modifier le réalisateur" if realisateur else "Nouveau réalisateur")
        self.setModal(True)
        self.resize(400, 300)
        self.setup_ui()
        
        if realisateur:
            self.load_realisateur_data()
    
    def setup_ui(self):
        layout = QVBoxLayout()
        
        # Formulaire
        form_layout = QFormLayout()
        
        self.nom_edit = QLineEdit()
        self.prenom_edit = QLineEdit()
        self.date_naissance_edit = QDateEdit()
        self.date_naissance_edit.setDate(QDate.currentDate())
        self.date_naissance_edit.setCalendarPopup(True)
        self.nationalite_edit = QLineEdit()
        self.biographie_edit = QTextEdit()
        self.biographie_edit.setMaximumHeight(100)
        
        form_layout.addRow("Nom *:", self.nom_edit)
        form_layout.addRow("Prénom *:", self.prenom_edit)
        form_layout.addRow("Date de naissance:", self.date_naissance_edit)
        form_layout.addRow("Nationalité:", self.nationalite_edit)
        form_layout.addRow("Biographie:", self.biographie_edit)
        
        layout.addLayout(form_layout)
        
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
    
    def load_realisateur_data(self):
        """Charger les données du réalisateur dans le formulaire"""
        if self.realisateur:
            self.nom_edit.setText(self.realisateur.nom)
            self.prenom_edit.setText(self.realisateur.prenom)
            if self.realisateur.date_naissance:
                self.date_naissance_edit.setDate(QDate.fromString(
                    self.realisateur.date_naissance.strftime("%Y-%m-%d"), "yyyy-MM-dd"
                ))
            self.nationalite_edit.setText(self.realisateur.nationalite or "")
            self.biographie_edit.setPlainText(self.realisateur.biographie or "")
    
    def get_realisateur_data(self):
        """Récupérer les données du formulaire"""
        nom = self.nom_edit.text().strip()
        prenom = self.prenom_edit.text().strip()
        
        if not nom or not prenom:
            raise ValueError("Le nom et le prénom sont obligatoires")
        
        date_naissance = None
        if self.date_naissance_edit.date() != QDate.currentDate():
            date_naissance = self.date_naissance_edit.date().toPython()
        
        return {
            'nom': nom,
            'prenom': prenom,
            'date_naissance': date_naissance,
            'nationalite': self.nationalite_edit.text().strip() or None,
            'biographie': self.biographie_edit.toPlainText().strip() or None
        }

class RealisateurView(QWidget):
    """Vue principale pour la gestion des réalisateurs"""
    
    # Signaux
    realisateur_selected = Signal(int)
    
    def __init__(self, controller: RealisateurController):
        super().__init__()
        self.controller = controller
        self.setup_ui()
        self.refresh_data()
    
    def setup_ui(self):
        layout = QVBoxLayout()
        
        # Titre
        title_label = QLabel("Gestion des Réalisateurs")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        layout.addWidget(title_label)
        
        # Barre d'outils
        toolbar_layout = QHBoxLayout()
        
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Rechercher un réalisateur...")
        self.search_edit.textChanged.connect(self.search_realisateurs)
        
        self.add_button = QPushButton("Ajouter")
        self.edit_button = QPushButton("Modifier")
        self.delete_button = QPushButton("Supprimer")
        self.refresh_button = QPushButton("Actualiser")
        
        self.add_button.clicked.connect(self.add_realisateur)
        self.edit_button.clicked.connect(self.edit_realisateur)
        self.delete_button.clicked.connect(self.delete_realisateur)
        self.refresh_button.clicked.connect(self.refresh_data)
        
        toolbar_layout.addWidget(QLabel("Recherche:"))
        toolbar_layout.addWidget(self.search_edit)
        toolbar_layout.addStretch()
        toolbar_layout.addWidget(self.add_button)
        toolbar_layout.addWidget(self.edit_button)
        toolbar_layout.addWidget(self.delete_button)
        toolbar_layout.addWidget(self.refresh_button)
        
        layout.addLayout(toolbar_layout)
        
        # Table des réalisateurs
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "ID", "Nom", "Prénom", "Date de naissance", "Nationalité", "Films"
        ])
        
        # Ajuster la largeur des colonnes
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        
        self.table.itemSelectionChanged.connect(self.on_selection_changed)
        self.table.itemDoubleClicked.connect(self.edit_realisateur)
        
        layout.addWidget(self.table)
        
        # Détails du réalisateur sélectionné
        details_group = QGroupBox("Détails")
        details_layout = QVBoxLayout()
        
        self.details_label = QLabel("Sélectionnez un réalisateur pour voir ses détails")
        self.details_label.setWordWrap(True)
        self.details_label.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        details_layout.addWidget(self.details_label)
        details_group.setLayout(details_layout)
        
        layout.addWidget(details_group)
        
        self.setLayout(layout)
    
    def refresh_data(self):
        """Actualiser les données de la table"""
        realisateurs_data = self.controller.get_realisateurs_with_films_count()
        
        self.table.setRowCount(len(realisateurs_data))
        
        for row, data in enumerate(realisateurs_data):
            realisateur = data['realisateur']
            films_count = data['films_count']
            
            self.table.setItem(row, 0, QTableWidgetItem(str(realisateur.id)))
            self.table.setItem(row, 1, QTableWidgetItem(realisateur.nom))
            self.table.setItem(row, 2, QTableWidgetItem(realisateur.prenom))
            
            date_naissance = ""
            if realisateur.date_naissance:
                date_naissance = realisateur.date_naissance.strftime("%d/%m/%Y")
            self.table.setItem(row, 3, QTableWidgetItem(date_naissance))
            
            self.table.setItem(row, 4, QTableWidgetItem(realisateur.nationalite or ""))
            self.table.setItem(row, 5, QTableWidgetItem(str(films_count)))
        
        self.on_selection_changed()
    
    def search_realisateurs(self):
        """Rechercher des réalisateurs"""
        search_term = self.search_edit.text().strip()
        
        if not search_term:
            self.refresh_data()
            return
        
        realisateurs = self.controller.search_realisateurs(search_term)
        
        self.table.setRowCount(len(realisateurs))
        
        for row, realisateur in enumerate(realisateurs):
            self.table.setItem(row, 0, QTableWidgetItem(str(realisateur.id)))
            self.table.setItem(row, 1, QTableWidgetItem(realisateur.nom))
            self.table.setItem(row, 2, QTableWidgetItem(realisateur.prenom))
            
            date_naissance = ""
            if realisateur.date_naissance:
                date_naissance = realisateur.date_naissance.strftime("%d/%m/%Y")
            self.table.setItem(row, 3, QTableWidgetItem(date_naissance))
            
            self.table.setItem(row, 4, QTableWidgetItem(realisateur.nationalite or ""))
            self.table.setItem(row, 5, QTableWidgetItem(str(len(realisateur.films))))
    
    def on_selection_changed(self):
        """Gérer le changement de sélection"""
        current_row = self.table.currentRow()
        
        if current_row >= 0:
            realisateur_id = int(self.table.item(current_row, 0).text())
            realisateur = self.controller.get_realisateur_by_id(realisateur_id)
            
            if realisateur:
                details = f"""
<b>Nom complet:</b> {realisateur.nom_complet}<br>
<b>Date de naissance:</b> {realisateur.date_naissance.strftime('%d/%m/%Y') if realisateur.date_naissance else 'Non spécifiée'}<br>
<b>Nationalité:</b> {realisateur.nationalite or 'Non spécifiée'}<br>
<b>Nombre de films:</b> {len(realisateur.films)}<br>
<b>Biographie:</b><br>
{realisateur.biographie or 'Aucune biographie disponible'}
                """
                self.details_label.setText(details)
                self.realisateur_selected.emit(realisateur_id)
        else:
            self.details_label.setText("Sélectionnez un réalisateur pour voir ses détails")
    
    def add_realisateur(self):
        """Ajouter un nouveau réalisateur"""
        dialog = RealisateurDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            try:
                data = dialog.get_realisateur_data()
                self.controller.create_realisateur(**data)
                self.refresh_data()
                QMessageBox.information(self, "Succès", "Réalisateur ajouté avec succès!")
            except ValueError as e:
                QMessageBox.warning(self, "Erreur", str(e))
            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"Erreur lors de l'ajout: {str(e)}")
    
    def edit_realisateur(self):
        """Modifier le réalisateur sélectionné"""
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Attention", "Veuillez sélectionner un réalisateur à modifier")
            return
        
        realisateur_id = int(self.table.item(current_row, 0).text())
        realisateur = self.controller.get_realisateur_by_id(realisateur_id)
        
        if not realisateur:
            QMessageBox.critical(self, "Erreur", "Réalisateur introuvable")
            return
        
        dialog = RealisateurDialog(self, realisateur)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            try:
                data = dialog.get_realisateur_data()
                self.controller.update_realisateur(realisateur_id, **data)
                self.refresh_data()
                QMessageBox.information(self, "Succès", "Réalisateur modifié avec succès!")
            except ValueError as e:
                QMessageBox.warning(self, "Erreur", str(e))
            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"Erreur lors de la modification: {str(e)}")
    
    def delete_realisateur(self):
        """Supprimer le réalisateur sélectionné"""
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Attention", "Veuillez sélectionner un réalisateur à supprimer")
            return
        
        realisateur_id = int(self.table.item(current_row, 0).text())
        realisateur = self.controller.get_realisateur_by_id(realisateur_id)
        
        if not realisateur:
            QMessageBox.critical(self, "Erreur", "Réalisateur introuvable")
            return
        
        # Vérifier s'il y a des films associés
        if realisateur.films:
            reply = QMessageBox.question(
                self, "Confirmation", 
                f"Ce réalisateur a {len(realisateur.films)} film(s) associé(s). "
                "Voulez-vous vraiment le supprimer ? (Les films seront également supprimés)",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply != QMessageBox.StandardButton.Yes:
                return
        
        reply = QMessageBox.question(
            self, "Confirmation", 
            f"Êtes-vous sûr de vouloir supprimer le réalisateur '{realisateur.nom_complet}' ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                self.controller.delete_realisateur(realisateur_id)
                self.refresh_data()
                QMessageBox.information(self, "Succès", "Réalisateur supprimé avec succès!")
            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"Erreur lors de la suppression: {str(e)}")
