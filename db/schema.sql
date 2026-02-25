-- MVP database schema for planning + hours registration

CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  naam TEXT NOT NULL,
  email TEXT NOT NULL UNIQUE,
  rol TEXT NOT NULL CHECK (rol IN ('planner', 'administratie', 'medewerker')),
  wachtwoord_hash TEXT NOT NULL,
  actief INTEGER NOT NULL DEFAULT 1,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE IF NOT EXISTS sessions (
  token TEXT PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users(id),
  expires_at TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS klanten (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  naam TEXT NOT NULL,
  actief INTEGER NOT NULL DEFAULT 1,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS projecten (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  klant_id INTEGER NOT NULL REFERENCES klanten(id),
  naam TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'actief',
  startdatum TEXT,
  einddatum TEXT,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS machines (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  naam TEXT NOT NULL,
  type TEXT,
  beschikbaar INTEGER NOT NULL DEFAULT 1,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS planning_items (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  medewerker_id INTEGER NOT NULL REFERENCES users(id),
  project_id INTEGER NOT NULL REFERENCES projecten(id),
  machine_id INTEGER REFERENCES machines(id),
  starttijd TEXT NOT NULL,
  eindtijd TEXT NOT NULL,
  item_type TEXT NOT NULL CHECK (item_type IN ('werk', 'verlof', 'ziekte')),
  notitie TEXT,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS uren_registraties (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  medewerker_id INTEGER NOT NULL REFERENCES users(id),
  klant_id INTEGER NOT NULL REFERENCES klanten(id),
  project_id INTEGER NOT NULL REFERENCES projecten(id),
  datum TEXT NOT NULL,
  status TEXT NOT NULL CHECK (status IN ('Concept', 'Aangeboden', 'Afgehandeld')) DEFAULT 'Concept',
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS uur_regels (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  urenregistratie_id INTEGER NOT NULL REFERENCES uren_registraties(id),
  handeling TEXT NOT NULL,
  starttijd TEXT NOT NULL,
  eindtijd TEXT NOT NULL,
  pauze_minuten INTEGER NOT NULL DEFAULT 0,
  netto_uren REAL NOT NULL,
  facturabel INTEGER NOT NULL,
  notitie TEXT,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS audit_log (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  entity_type TEXT NOT NULL,
  entity_id INTEGER NOT NULL,
  actie TEXT NOT NULL,
  uitgevoerd_door INTEGER REFERENCES users(id),
  tijdstip TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  oude_waarde TEXT,
  nieuwe_waarde TEXT
);

CREATE INDEX IF NOT EXISTS idx_uren_status ON uren_registraties(status);
CREATE INDEX IF NOT EXISTS idx_planning_medewerker_start ON planning_items(medewerker_id, starttijd);

CREATE INDEX IF NOT EXISTS idx_sessions_user ON sessions(user_id);
