"""
Modèle Realisateur avec SQLAlchemy
"""
from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime

class Realisateur(Base):
    __tablename__ = "realisateurs"
    
    id = Column(Integer, primary_key=True, index=True)
    nom = Column(String(100), nullable=False, index=True)
    prenom = Column(String(100), nullable=False)
    date_naissance = Column(DateTime, nullable=True)
    nationalite = Column(String(50), nullable=True)
    biographie = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relation avec les films
    films = relationship("Film", back_populates="realisateur", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Realisateur(id={self.id}, nom='{self.nom}', prenom='{self.prenom}')>"
    
    @property
    def nom_complet(self):
        """Retourne le nom complet du réalisateur"""
        return f"{self.prenom} {self.nom}"
    
    def to_dict(self):
        """Convertit l'objet en dictionnaire"""
        return {
            'id': self.id,
            'nom': self.nom,
            'prenom': self.prenom,
            'date_naissance': self.date_naissance.isoformat() if self.date_naissance else None,
            'nationalite': self.nationalite,
            'biographie': self.biographie,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

