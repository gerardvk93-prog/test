# Planning + Urenregistratie MVP (rewrite)

Deze branch bevat een herschreven, opgeschoonde v1 van de app met dezelfde kernflow:
- login met token
- planning beheren
- uren registreren
- statusflow naar administratie

## Snel starten
```bash
python3 scripts_init_db.py
python3 scripts_seed_demo.py
python3 -m unittest discover -s tests -v
python3 -m src.planning_app.api
```

Open daarna: `http://localhost:8000`

## Demo logins
- planner: `planner@example.com` / `welkom123`
- administratie: `administratie@example.com` / `welkom123`
- medewerker: `medewerker@example.com` / `welkom123`

## API endpoints (v1)
- `POST /auth/login`
- `GET /me`
- `GET /planning-items`
- `POST /planning-items`
- `GET /registrations`
- `POST /hour-rules`
- `POST /registration-status`

Alle beschermde routes vereisen `Authorization: Bearer <token>`.

## Deploy
- Render: `render.yaml`
- Fly.io: `fly.toml` + `Dockerfile`
