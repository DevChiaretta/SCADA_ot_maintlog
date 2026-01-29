# SCADA OT MaintLog (Django Demo)

Mini demo “industrial OT/SCADA vibe” per portfolio: dashboard pubblica read-only + API (DRF) + export CSV + admin (solo debug).

## Features
- Public dashboard (vanilla HTML/CSS/JS)
- REST API (Django REST Framework)
- Read-only public mode via env `PUBLIC_DEMO=1`
- Export `workorders.csv`
- Admin panel (solo in DEBUG)

## Run (Windows / PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# migrazioni
python manage.py migrate

# (opzionale) seed demo data
python manage.py seed_demo

# avvio in modalità demo pubblica
$env:PUBLIC_DEMO="1"
python manage.py runserver
