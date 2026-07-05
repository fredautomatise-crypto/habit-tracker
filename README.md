# Habit Tracker

## Lancer en local
```
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Puis ouvre http://127.0.0.1:5000

## Déployer (Render / Railway / PythonAnywhere)
- Commande de démarrage : `gunicorn app:app`
- Pense à définir la variable d'environnement `SECRET_KEY`
- SQLite (`database.db`) est créé automatiquement au premier lancement (via `create_tables()` dans `app.py`)

## Structure
- `app.py` : routes et logique
- `models.py` : tables SQLite (User, Habit, HabitLog, Availability)
- `templates/` : pages HTML (Tailwind CDN + HTMX)
