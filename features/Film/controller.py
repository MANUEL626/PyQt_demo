"""
Contrôleur pour la gestion des films
"""
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List, Optional
from datetime import datetime, date
from .model import Film
from ..realisateur.model import Realisateur

class FilmController:
    def __init__(self, db: Session):
        self.db = db
    
    def create_film(self, titre: str, realisateur_id: int,
                   duree_minutes: Optional[int] = None, genre: Optional[str] = None,
                   synopsis: Optional[str] = None,
                   date_sortie: Optional[date] = None) -> Optional[Film]:
        """Créer un nouveau film"""
        # Vérifier que le réalisateur existe
        realisateur = self.db.query(Realisateur).filter(Realisateur.id == realisateur_id).first()
        if not realisateur:
            return None
        
        film = Film(
            titre=titre,
            realisateur_id=realisateur_id,
            duree_minutes=duree_minutes,
            genre=genre,
            synopsis=synopsis,
            date_sortie=date_sortie
        )
        self.db.add(film)
        self.db.commit()
        self.db.refresh(film)
        return film
    
    def get_film_by_id(self, film_id: int) -> Optional[Film]:
        """Récupérer un film par son ID"""
        return self.db.query(Film).filter(Film.id == film_id).first()
    
    def get_all_films(self) -> List[Film]:
        """Récupérer tous les films"""
        return self.db.query(Film).order_by(Film.titre).all()
    
    def get_films_by_realisateur(self, realisateur_id: int) -> List[Film]:
        """Récupérer tous les films d'un réalisateur"""
        return self.db.query(Film).filter(Film.realisateur_id == realisateur_id).order_by(Film.titre).all()
    
    def search_films(self, search_term: str) -> List[Film]:
        """Rechercher des films par titre ou genre"""
        return self.db.query(Film).filter(
            or_(
                Film.titre.ilike(f"%{search_term}%"),
                Film.genre.ilike(f"%{search_term}%")
            )
        ).order_by(Film.titre).all()
    
    def get_films_by_genre(self, genre: str) -> List[Film]:
        """Récupérer tous les films d'un genre"""
        return self.db.query(Film).filter(Film.genre.ilike(f"%{genre}%")).order_by(Film.titre).all()
    
    def update_film(self, film_id: int, **kwargs) -> Optional[Film]:
        """Mettre à jour un film"""
        film = self.get_film_by_id(film_id)
        if not film:
            return None
        
        for key, value in kwargs.items():
            if hasattr(film, key):
                setattr(film, key, value)
        
        film.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(film)
        return film
    
    def delete_film(self, film_id: int) -> bool:
        """Supprimer un film"""
        film = self.get_film_by_id(film_id)
        if not film:
            return False
        
        self.db.delete(film)
        self.db.commit()
        return True
    

