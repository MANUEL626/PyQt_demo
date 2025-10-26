"""
Configuration de la base de données PostgreSQL avec SQLAlchemy
"""
import os
from sqlalchemy import create_engine, MetaData
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

# Configuration de la base de données
DATABASE_URL = os.getenv('DATABASE_URL')

# Créer le moteur SQLAlchemy
engine = create_engine(DATABASE_URL, echo=True)

# Créer la session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base pour les modèles déclaratifs
Base = declarative_base()

# Métadonnées pour les migrations
metadata = MetaData()

def get_db():
    """Générateur de session de base de données"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_tables():
    """Créer toutes les tables dans la base de données"""
    Base.metadata.create_all(bind=engine)

def drop_tables():
    """Supprimer toutes les tables de la base de données"""
    Base.metadata.drop_all(bind=engine)
