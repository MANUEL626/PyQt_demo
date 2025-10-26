"""
Modèle Film avec SQLAlchemy
"""
from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Date
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime

class Film(Base):
    __tablename__ = "films"
    
    id = Column(Integer, primary_key=True, index=True)
    titre = Column(String(200), nullable=False, index=True)
    duree_minutes = Column(Integer, nullable=True)
    genre = Column(String(100), nullable=True)
    synopsis = Column(Text, nullable=True)
    date_sortie = Column(Date, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Clé étrangère vers le réalisateur
    realisateur_id = Column(Integer, ForeignKey("realisateurs.id"), nullable=False)
    
    # Relation avec le réalisateur
    realisateur = relationship("Realisateur", back_populates="films")
    
    def __repr__(self):
        return f"<Film(id={self.id}, titre='{self.titre}')>"
    
    @property
    def duree_formatee(self):
        """Retourne la durée formatée en heures et minutes"""
        if not self.duree_minutes:
            return "Non spécifiée"
        heures = self.duree_minutes // 60
        minutes = self.duree_minutes % 60
        if heures > 0:
            return f"{heures}h {minutes}min"
        return f"{minutes}min"
    
    def to_dict(self):
        """Convertit l'objet en dictionnaire"""
        return {
            'id': self.id,
            'titre': self.titre,
            'duree_minutes': self.duree_minutes,
            'genre': self.genre,
            'synopsis': self.synopsis,
            'date_sortie': self.date_sortie.isoformat() if self.date_sortie else None,
            'realisateur_id': self.realisateur_id,
            'realisateur_nom': self.realisateur.nom_complet if self.realisateur else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

