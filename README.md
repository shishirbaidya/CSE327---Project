# UniTrade — Student-to-Student Marketplace
A semester final project for **CSE327: Software Engineering**.

## Group Members
| Name          | Student ID   |
|---------------|--------------|
| Shesir Baidya |[ 2413774642 ]|

## Run locally

PostgreSQL must be running, and the `unitrade` database must exist. On macOS with Homebrew, run these once (skip them if you already did):

```bash
brew services start postgresql
createdb unitrade
```

### Backend

For a new environment, use Python 3.12 explicitly so macOS does not select its older system Python:

```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

If `backend/.venv` already exists, activate it with `source backend/.venv/bin/activate` from the project root, then start the API with `python -m uvicorn app.main:app --reload` from `backend/`. The API docs are at <http://localhost:8000/docs>.

### Frontend

In a second terminal, from the project root:

```bash
cd frontend
npm ci
npm run dev
```

Open <http://localhost:5173>. The frontend forwards API and upload requests to the backend on port 8000.
