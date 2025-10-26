# Gestionnaire de Films et Réalisateurs

Application PyQt avec architecture MVC pour gérer des films et leurs réalisateurs.

## Technologies utilisées

- **PyQt6** : Interface graphique moderne
- **SQLAlchemy** : ORM pour la gestion de la base de données
- **PostgreSQL** : Base de données relationnelle
- **Architecture MVC** : Séparation claire des responsabilités

## Installation

### Prérequis

1. **Python 3.8+** installé
2. **PostgreSQL** installé et en cours d'exécution
3. Une base de données PostgreSQL créée

### Configuration

1. Clonez ou téléchargez le projet
2. Installez les dépendances :
   ```bash
   pip install -r requirements.txt
   ```

3. Configurez la base de données :
   - Copiez `env.example` vers `.env`
   - Modifiez la variable `DATABASE_URL` avec vos paramètres de connexion PostgreSQL
   - Exemple : `DATABASE_URL=postgresql://postgres:password@localhost:5432/films_db`

4. Lancez l'application :
   ```bash
   python main.py
   ```

## Structure du projet

```
PyQt_demo/
├── main.py                 # Application principale
├── database.py             # Configuration de la base de données
├── requirements.txt        # Dépendances Python
├── env.example            # Exemple de configuration
└── features/              # Modules MVC
    ├── realisateur/       # Module réalisateurs
    │   ├── model.py      # Modèle SQLAlchemy
    │   ├── controller.py # Logique métier
    │   └── view.py       # Interface PyQt
    └── Film/             # Module films
        ├── model.py      # Modèle SQLAlchemy
        ├── controller.py # Logique métier
        └── view.py       # Interface PyQt
```

## Fonctionnalités

### Gestion des réalisateurs
- ✅ Ajouter, modifier, supprimer des réalisateurs
- ✅ Recherche par nom/prénom
- ✅ Affichage des détails et biographie
- ✅ Comptage des films associés

### Gestion des films
- ✅ Ajouter, modifier, supprimer des films
- ✅ Association avec un réalisateur
- ✅ Recherche par titre/genre
- ✅ Filtrage par année
- ✅ Gestion des notes IMDB, budget, recettes
- ✅ Calcul automatique du bénéfice

### Statistiques
- ✅ Vue d'ensemble des données
- ✅ Top 5 des films les mieux notés
- ✅ Statistiques budgétaires
- ✅ Actualisation automatique

## Architecture MVC

### Modèles (Model)
- `Realisateur` : Modèle SQLAlchemy pour les réalisateurs
- `Film` : Modèle SQLAlchemy pour les films
- Relations entre les entités

### Contrôleurs (Controller)
- `RealisateurController` : Logique métier pour les réalisateurs
- `FilmController` : Logique métier pour les films
- Gestion des opérations CRUD

### Vues (View)
- `RealisateurView` : Interface PyQt pour les réalisateurs
- `FilmView` : Interface PyQt pour les films
- `StatisticsWidget` : Affichage des statistiques

## Utilisation

1. **Premier lancement** : L'application vous proposera de créer les tables de base de données
2. **Ajout de données** : Utilisez les boutons "Ajouter" dans chaque onglet
3. **Modification** : Double-cliquez sur un élément ou utilisez le bouton "Modifier"
4. **Recherche** : Utilisez les champs de recherche dans chaque onglet
5. **Statistiques** : Consultez l'onglet "Statistiques" pour un aperçu global

## Raccourcis clavier

- `F5` : Actualiser toutes les données
- `Ctrl+Q` : Quitter l'application

## Développement

### Code style
Le projet utilise `black` pour le formatage automatique du code :
```bash
black .
```

### Linting
Utilisez `flake8` pour vérifier la qualité du code :
```bash
flake8 .
```

## Support

Pour toute question ou problème, consultez la documentation des technologies utilisées :
- [PyQt6 Documentation](https://doc.qt.io/qtforpython/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)

