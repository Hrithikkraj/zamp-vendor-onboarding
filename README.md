# Vendor Onboarding Desk

## Run it on Windows

From the project folder:

```powershell
.\start.bat
```

You need Python 3.11+ and Node 20+.

### Terminal 1: backend

```powershell
cd backend
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m scripts.make_seed_data
.venv\Scripts\python -m uvicorn app.main:app --reload
```

After the first run, skip setup and seed lines.

### Terminal 2: frontend

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

## Seed dashboard history

```powershell
cd backend
python -m scripts.seed_demo_history
```

The script refuses to overwrite existing runs. To rebuild only demo history:

```powershell
python -m scripts.seed_demo_history --force
```

The seeded 24 scenario runs use the real pipeline and are distributed across the last 14 days. `--force` resets existing runs, submissions, related history and uploaded files before reseeding; use it only when you intend to replace that local history.
