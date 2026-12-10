# Gestion des rendez-vous d'un cabinet médical

Projet Django avec administration, espace patient et API REST.

## Installation

Le cas demande Python 3.12 ou supérieur et Django 5.2.

uv sync
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py setup_case_study
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver

Administration : /admin/
Accueil patients : /
API REST : /api/

La commande setup_case_study crée les données de démonstration, le groupe
« Secrétaires », ses permissions et le compte secretaire1. Elle ne définit
pas de mot de passe pour ce compte. Après son exécution, définissez-le avec
python manage.py changepassword secretaire1.

Les spécialités et médecins sont consultables sans connexion. La prise de
rendez-vous et la consultation du dossier nécessitent un compte patient.
Créez les comptes patients dans l'administration, puis définissez leur mot
de passe depuis Utilisateurs.
