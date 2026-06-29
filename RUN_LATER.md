# InstaGuardian Folder Format

Use this project in this structure:

```text
InstaGuardian-main/
|-- backend/
|   |-- accounts/
|   |-- comments/
|   |-- instaguardian/
|   |-- ml_inference/
|   |-- posts/
|   |-- stories/
|   |-- manage.py
|   |-- requirements.txt
|   `-- venv/                optional, can be recreated
|-- frontend/
|   |-- src/
|   |-- package.json
|   |-- vite.config.js
|   `-- node_modules/        optional, can be recreated
|-- media/                   uploaded images/videos/stories
|-- ml/
|   |-- models/
|   |   |-- model.pkl
|   |   `-- vectorizer.pkl
|   `-- train_model.py
|-- start-backend.bat
|-- start-frontend.bat
`-- RUN_LATER.md
```

## Important folders/files to keep

- `backend/`
- `frontend/`
- `media/`
- `ml/models/model.pkl`
- `ml/models/vectorizer.pkl`

## Safe to recreate later

- `backend/venv/`
- `frontend/node_modules/`
- `frontend/dist/`
- `__pycache__/`

## Start later on Windows

Backend:

```powershell
.\start-backend.bat
```

Frontend:

```powershell
.\start-frontend.bat
```

## First-time setup if moved to another PC

1. Install Python 3.12+ and Node.js.
2. Keep the folder structure shown above.
3. Make sure these ML files exist:
   - `ml/models/model.pkl`
   - `ml/models/vectorizer.pkl`
4. Run:
   - `.\start-backend.bat`
   - `.\start-frontend.bat`

## Ports

- Backend: `http://localhost:8000`
- Frontend: `http://localhost:5173`

## Notes

- Uploaded post media and stories are stored in `media/`.
- If media does not show, make sure backend is running before frontend.
- If you move the project folder, move the full project, not only `frontend` or `backend`.
