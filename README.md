# Planning + Urenregistratie MVP

Deze repository bevat nu zowel het functioneel ontwerp als een eerste technische backend-basis.

## Inhoud
- `FUNCTIONEEL_ONTWERP_MVP.md`: functioneel ontwerp (fase 1).
- `db/schema.sql`: relationeel datamodel.
- `src/planning_app/hours.py`: business rules voor urenberekening en statusflow.
- `src/planning_app/service.py`: applicatieservice met autorisatie + domeinregels.
- `src/planning_app/api.py`: lichte HTTP API (zonder externe framework dependency).
- `scripts_init_db.py`: initialiseert `planning_app.db` met schema.
- `tests/`: unit tests voor uurregels en service-workflows.
- `.github/workflows/ci.yml`: automatische tests in GitHub Actions.

## Snel starten
```bash
python3 scripts_init_db.py
python3 -m unittest discover -s tests -v
```

## API lokaal starten
```bash
python3 -m src.planning_app.api
```

### Health check
```bash
curl http://localhost:8000/health
```

### Registraties ophalen (medewerker ziet alleen eigen)
```bash
curl -H "X-User-Id: 3" -H "X-Role: medewerker" http://localhost:8000/registrations
```

### Uurregel toevoegen
```bash
curl -X POST http://localhost:8000/hour-rules \
  -H "Content-Type: application/json" \
  -H "X-User-Id: 3" -H "X-Role: medewerker" \
  -d '{
    "urenregistratie_id": 100,
    "handeling": "frezen",
    "starttijd": "2026-01-10T13:00:00",
    "eindtijd": "2026-01-10T17:00:00",
    "pauze_minuten": 30,
    "op_zaak": false
  }'
```

### Statusovergang (planner/admin)
```bash
curl -X POST http://localhost:8000/registration-status \
  -H "Content-Type: application/json" \
  -H "X-User-Id: 1" -H "X-Role: planner" \
  -d '{"urenregistratie_id": 100, "status": "Aangeboden"}'
```

## Volgende stap
- Auth met echte wachtwoordverificatie/token.
- Planning endpoints.
- Frontend (web + mobiel) op deze API.
