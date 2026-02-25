# Planning + Urenregistratie MVP

Deze repository bevat een backend + simpele frontend v1 om planner, administratie en medewerker direct te kunnen bekijken.

## Inhoud
- `FUNCTIONEEL_ONTWERP_MVP.md`: functioneel ontwerp (fase 1).
- `db/schema.sql`: relationeel datamodel incl. sessies.
- `src/planning_app/auth.py`: wachtwoordhashing en login/sessie-validatie.
- `src/planning_app/service.py`: business rules + autorisatie voor urenworkflow.
- `src/planning_app/api.py`: API + statische frontend serving (`web/`).
- `web/`: eenvoudige role-based frontend (planner/admin/medewerker schermen).
- `scripts_init_db.py`: initialiseert `planning_app.db` met schema.
- `scripts_seed_demo.py`: seedt demo data (met demo logins).
- `scripts_run_production.py`: production entrypoint (init schema + run server).
- `render.yaml`: 1-click deploy configuratie voor Render.
- `tests/`: unit tests voor auth, urenregels en service-workflows.
- `.github/workflows/ci.yml`: automatische tests in GitHub Actions.

## Snel lokaal starten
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
- `POST /auth/login`  -> token
- `GET /me` -> ingelogde user
- `GET /planning-items`
- `POST /planning-items` (planner/admin)
- `GET /registrations`
- `POST /hour-rules`
- `POST /registration-status`

Alle beschermde routes vereisen `Authorization: Bearer <token>`.

## Publieke web testomgeving (Render)
1. Push deze repo naar GitHub.
2. Maak in Render een nieuwe **Blueprint** service en wijs naar deze repo.
3. Render leest `render.yaml` en start met `python scripts_run_production.py`.
4. Na deploy krijg je een publieke URL zoals `https://planning-app-mvp.onrender.com`.

Op Render worden schema + demo data automatisch klaargezet via `scripts_run_production.py` en `SEED_DEMO_DATA=true`.


## Deploy op Fly.io
1. Installeer en login op Fly CLI (`fly auth login`).
2. Controleer/aanpas appnaam in `fly.toml` (standaard `planning-app-mvp`).
3. Launch/deploy:
```bash
fly launch --copy-config --no-deploy
fly deploy
```
4. Open de app:
```bash
fly open
```

`fly.toml` staat al ingesteld op poort `8080` met `SEED_DEMO_DATA=true`, zodat de demo-accounts direct beschikbaar zijn na deploy.

> Let op: zonder Fly volume gebruikt SQLite een tijdelijke filesystem-laag. Voor persistente data kun je later een Fly volume koppelen en `PLANNING_APP_DB_PATH` daarop zetten.

## Volgende stap
- Planning bewerken/verwijderen + filteren per periode.
- Uurregels ophalen per registratie.
- Workflow stap voor stap verder aanscherpen op basis van feedback uit de 3 v1-frontend schermen.
