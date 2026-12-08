# UniTrade — Student-to-Student Marketplace
A semester final project for **CSE327: Software Engineering**.

## Group Members
| Name          | Student ID   |
|---------------|--------------|
| Shesir Baidya |[ 2413774642 ]|

## Run locally


```bash
brew services start postgresql
createdb unitrade
```

### Backend

```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

### Frontend

In a second terminal, from the project root:

```bash
cd frontend
npm ci
npm run dev
```

Open to accesss : <http://localhost:5173>