# Functioneel ontwerp fase 1 (MVP)

## 1. Doel van de applicatie
Deze applicatie ondersteunt een loonbedrijf met:
- planning van medewerkers op uurniveau;
- handmatige urenregistratie per handeling;
- gecontroleerde overdracht van uren van planner naar administratie.

Het systeem bestaat uit een webapplicatie (kantoor) en mobiele ondersteuning (personeel buiten).

## 2. Rollen en rechten

### 2.1 Planner (kantoor)
**Rechten (hoogste niveau):**
- alle planningen bekijken, maken, wijzigen en verwijderen;
- alle uren bekijken en corrigeren;
- beschikbaarheid, verlof en ziekte registreren;
- uren aanbieden aan administratie;
- alle klanten/projecten/medewerkers inzien.

### 2.2 Administratie (kantoor)
**Rechten (hoogste niveau):**
- alle aangeboden uren bekijken per klant/project/periode;
- uren administratief afhandelen;
- status beheren van aangeleverde uren.

### 2.3 Medewerker (buitendienst)
**Rechten (beperkt tot eigen data):**
- eigen planning bekijken (dag/week/maand);
- eigen uren registreren en wijzigen zolang deze niet zijn aangeboden;
- notities toevoegen bij planning en/of uurregels;
- eigen verlof/ziekte-informatie bekijken.

## 3. Kernprocessen

### 3.1 Proces planning
1. Planner maakt planning per medewerker op uurniveau.
2. Planner koppelt planning aan klant en project.
3. Optioneel koppelt planner een machine aan de geplande taak.
4. Medewerker ziet alleen eigen planning in de app.

### 3.2 Proces uren registreren
1. Medewerker voert handmatig één of meerdere uurregels in.
2. Per uurregel kiest medewerker een handeling (bijv. frezen, zaaien).
3. Medewerker registreert pauze los van de werkblokken.
4. Systeem berekent netto werktijd op basis van begin/eindtijd minus pauze.
5. Categorie **op zaak** wordt als niet-facturabel gemarkeerd; overige uren zijn facturabel.

### 3.3 Proces aanbieden aan administratie
1. Medewerker registreert uren.
2. Planner controleert en corrigeert waar nodig.
3. Planner zet uren op status **Aangeboden**.
4. Administratie ziet alleen aangeboden regels in afhandeloverzicht.
5. Administratie zet status op **Afgehandeld** na verwerking.

## 4. Datamodel (MVP)

### 4.1 Entiteiten
- **Gebruiker**: id, naam, e-mail, rol, wachtwoordhash, actief.
- **Medewerkerprofiel**: gebruiker_id, dienstverband_status.
- **Klant**: id, naam, contactgegevens, actief.
- **Project**: id, klant_id, naam, status, startdatum, einddatum.
- **Machine** (optioneel in fase 1): id, naam/type, beschikbaarheid.
- **PlanningItem**: id, medewerker_id, project_id, machine_id (optioneel), starttijd, eindtijd, type (werk/verlof/ziekte), notitie.
- **UrenRegistratie**: id, medewerker_id, klant_id, project_id, datum, status (Concept/Aangeboden/Afgehandeld), aangemaakt_op.
- **UurRegel**: id, urenregistratie_id, handeling, starttijd, eindtijd, pauze_minuten, netto_uren, facturabel, notitie.
- **AuditLog**: id, entity_type, entity_id, actie, uitgevoerd_door, tijdstip, oude_waarde, nieuwe_waarde.

### 4.2 Statusmodel uren
- **Concept**: medewerker/planner kan aanpassen.
- **Aangeboden**: geblokkeerd voor medewerker; zichtbaar voor administratie.
- **Afgehandeld**: administratief verwerkt, alleen leesbaar tenzij planner/admin heropent.

## 5. Schermenoverzicht

### 5.1 Planner web
1. **Dashboard planner**
   - openstaande concepturen;
   - te controleren uren;
   - aangeboden/afgehandelde totalen.
2. **Planning board (dag/week/maand)**
   - filter op medewerker, klant, project;
   - planning op uurniveau;
   - markering verlof/ziekte;
   - optionele machinekolom.
3. **Urencontrole**
   - lijst met uurregels per medewerker/project;
   - correctie van tijden, handeling, pauze, notitie;
   - knop “Aanbieden aan administratie”.

### 5.2 Administratie web
1. **Aangeboden uren-overzicht**
   - filter op klant, project, periode, medewerker.
2. **Afhandelpagina**
   - detailregels per project;
   - statuswijziging naar afgehandeld.

### 5.3 Medewerker mobiel + web
1. **Mijn planning**
   - dag/week/maandweergave;
   - details met klant/project/notitie.
2. **Uren registreren**
   - meerdere blokken per dag (bijv. 13:00–14:00 frezen, 14:00–16:00 zaaien);
   - pauze in minuten los invoeren;
   - notitieveld.
3. **Mijn urenstatus**
   - concept / aangeboden / afgehandeld.

## 6. Validaties en businessregels
- Eindtijd moet later zijn dan starttijd.
- Pauze kan niet negatief zijn en niet groter dan totale blokduur.
- Netto uren worden automatisch berekend en afgerond op 2 decimalen.
- Medewerker kan geen uren van andere medewerkers zien of bewerken.
- Na status **Aangeboden** kan medewerker uurregels niet meer wijzigen.
- Planner en administratie mogen alle gegevens bekijken; wijzigingen worden gelogd.

## 7. Beveiliging en compliance
- Authenticatie met gebruikersnaam/e-mail + wachtwoord.
- Autorisatie op basis van rol (planner, administratie, medewerker).
- Dataretentie:
  - operationele gegevens: minimaal 365 dagen beschikbaar;
  - auditlog: bewaartermijn 2 maanden.

## 8. Dashboard (basis in MVP)
Minimaal dashboard met:
- totaal geregistreerde uren per periode;
- openstaande concepturen;
- aangeboden uren per klant/project;
- aantal nog af te handelen dossiers door administratie.

## 9. Niet in fase 1 (bewust uitgesteld)
- automatische timer/start-stop uren;
- boekhoud- of loonpakketkoppelingen;
- uitgebreide rapportagemodule/export;
- terugkerende planning;
- geavanceerde multi-vestigingfunctionaliteit.

## 10. Acceptatiecriteria fase 1
1. Medewerker kan eigen planning zien en uren met pauzes registreren.
2. Planner kan planning beheren, uren controleren en aanbieden.
3. Administratie kan aangeboden uren zien en afhandelen.
4. Rechtenmodel voorkomt inzage buiten eigen rol/autorisatie.
5. Auditregels worden opgeslagen voor relevante mutaties.
6. Gegevens en auditlog volgen afgesproken bewaartermijnen.
