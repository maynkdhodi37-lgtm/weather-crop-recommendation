# MVC Migration Notes

This is a first-stage MVC-oriented migration of the supplied project.

## Mapping
- `frontend/pages/`: Streamlit Views. The folder name is intentionally preserved because Streamlit discovers pages there.
- `backend/controllers/`: Flask request handlers (controller layer).
- `backend/routes/`: compatibility modules that export controller blueprints to `backend/app.py`.
- `backend/services/`: business logic and reusable operations.
- `backend/database/`: SQLite connection and schema.
- `backend/ml_models/`: the single runtime ML model artifact.
- `ml/`: model training, evaluation and dataset utilities.

## Important
- The original project-root `.env` was not included. Copy your own local `.env` into the project root; do not rename `.env.example` to `.env` without filling valid values.
- The SQLite database was copied from the uploaded archive. Keep a separate backup before running migrations or schema changes.
- The `.git` directory and Python cache files were excluded to keep the archive clean.
- The Streamlit `pages/` folder was preserved to avoid breaking page discovery/navigation.
- This is not yet a complete data-layer MVC refactor: some SQL statements remain in Flask controller handlers. The next refactoring stage should move those queries into dedicated model/repository modules and then test each endpoint.
