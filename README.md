# Centre Manager

Application web complète de gestion de centre (présences, bibliothèque, parents, parrains, subventions, rapports mairie) avec Django + PostgreSQL + Docker.

## Fonctionnalités

- Gestion des comptes utilisateurs avec rôles (`ADMIN`, `STAFF`, `PARENT`, `SPONSOR`) + suspension.
- Gestion des élèves avec affectation parent/parrain.
- Présences manuelles + endpoint IoT RFID pour badge à l'entrée.
- Bibliothèque: catalogue livres et emprunts.
- Parents: consultation présence et historique emprunts de leurs enfants.
- Parrains: consultation des notes et fil de discussion.
- Subventions et génération de rapports mairie.
- Tableau de bord web par rôle.
- Administration complète via Django admin (`/admin`).

## Stack

- Python 3.12
- Django 5.1
- Django REST Framework
- PostgreSQL 16
- Docker / Docker Compose
- Gunicorn

## Démarrage rapide

1. Copier les variables d'environnement:

```bash
cp .env.example .env
```

2. Lancer l'application:

```bash
docker compose up --build
```

3. Ouvrir:

- Web: http://localhost:8000
- Admin: http://localhost:8000/admin

Un superutilisateur est créé automatiquement avec les variables `DJANGO_SUPERUSER_*`.

## API clés

- `POST /api/iot/rfid-checkin/` : scan RFID pour enregistrer une présence.
- `GET /api/parent/attendance/` : présence des enfants pour le parent connecté.
- `GET /api/parent/borrow-history/` : historique d'emprunts des enfants.
- `GET /api/sponsor/grades/` : notes des élèves parrainés.
- `POST /api/reports/generate/` : génération d'un rapport mairie.

## Développement local sans PostgreSQL (optionnel)

Pour exécuter rapidement les tests en sqlite:

```bash
USE_SQLITE=1 python manage.py test
```
