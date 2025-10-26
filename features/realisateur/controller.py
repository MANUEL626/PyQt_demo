"""
Contrôleur pour la gestion des réalisateurs
"""
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List, Optional
from datetime import datetime
from .model import Realisateur

class RealisateurController:
    def __init__(self, db: Session):
        self.db = db
    
    def create_realisateur(self, nom: str, prenom: str, date_naissance: Optional[datetime] = None,
                          nationalite: Optional[str] = None, biographie: Optional[str] = None) -> Realisateur:
        """Créer un nouveau réalisateur"""
        realisateur = Realisateur(
            nom=nom,
            prenom=prenom,
            date_naissance=date_naissance,
            nationalite=nationalite,
            biographie=biographie
        )
        self.db.add(realisateur)
        self.db.commit()
        self.db.refresh(realisateur)
        return realisateur
    
    def get_realisateur_by_id(self, realisateur_id: int) -> Optional[Realisateur]:
        """Récupérer un réalisateur par son ID"""
        return self.db.query(Realisateur).filter(Realisateur.id == realisateur_id).first()
    
    def get_all_realisateurs(self) -> List[Realisateur]:
        """Récupérer tous les réalisateurs"""
        return self.db.query(Realisateur).order_by(Realisateur.nom, Realisateur.prenom).all()
    
    def search_realisateurs(self, search_term: str) -> List[Realisateur]:
        """Rechercher des réalisateurs par nom ou prénom"""
        return self.db.query(Realisateur).filter(
            or_(
                Realisateur.nom.ilike(f"%{search_term}%"),
                Realisateur.prenom.ilike(f"%{search_term}%")
            )
        ).order_by(Realisateur.nom, Realisateur.prenom).all()
    
    def update_realisateur(self, realisateur_id: int, **kwargs) -> Optional[Realisateur]:
        """Mettre à jour un réalisateur"""
        realisateur = self.get_realisateur_by_id(realisateur_id)
        if not realisateur:
            return None
        
        for key, value in kwargs.items():
            if hasattr(realisateur, key):
                setattr(realisateur, key, value)
        
        realisateur.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(realisateur)
        return realisateur
    
    def delete_realisateur(self, realisateur_id: int) -> bool:
        """Supprimer un réalisateur"""
        realisateur = self.get_realisateur_by_id(realisateur_id)
        if not realisateur:
            return False
        
        self.db.delete(realisateur)
        self.db.commit()
        return True
    
    def get_realisateurs_with_films_count(self) -> List[dict]:
        """Récupérer les réalisateurs avec le nombre de films"""
        realisateurs = self.db.query(Realisateur).all()
        result = []
        for realisateur in realisateurs:
            result.append({
                'realisateur': realisateur,
                'films_count': len(realisateur.films)
            })
        return result

