# RiepuCentrs

Mācību projekts. Viena darba vieta riepu maiņai darba dienās no 9.00 līdz 18.00. Katalogs, rezervācijas un pieci lasīšanas rīki Claude izmanto kopīgu SQLite datubāzi.

Python 3.12 · FastAPI · SQLite · Jinja2 · MCP

## Palaišana

Windows vidē ar Python 3.12 palaidiet `start.bat`. Pirmajā reizē izvēlieties privātu administratora lietotājvārdu un unikālu paroli (vismaz 12 rakstzīmes). Terminālī parole nav redzama. Pēc servera starta atveriet [sākumlapu](http://127.0.0.1:8000) vai [administrāciju](http://127.0.0.1:8000/admin). Apturēšanai izmantojiet Ctrl+C.

Manuāli no projekta saknes (Linux vai macOS):

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python configure.py
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Windows manuālai palaišanai aktivizācijas vietā lietojiet `.venv\Scripts\python.exe` katrā Python komandā. Lokāli lietotne pirmajā palaišanā izveido serviss.db. Neaugšupielādējiet šo failu vai .env. Publiskai izvietošanai paredzēts render.yaml ar atsevišķu Turso Cloud datubāzi. Izvēlieties **libSQL** dzinēju (SQLite atzars). Render instalē requirements-render.txt un nolasa TURSO_DATABASE_URL un TURSO_AUTH_TOKEN. Lokāli bez šiem mainīgajiem darbojas standarta SQLite.

## Pārbaudes

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
python check_mcp.py http://127.0.0.1:8000/mcp
```

Pēdējo komandu izpildiet otrā terminālī, kamēr darbojas serveris. MCP adrese ir /mcp. Rīki ir brivie_laiki, meklet_riepas, meklet_diskus, auto_izmeri un pakalpojumu_cenas.

- [Tehniskais apraksts un publicēšana](docs/TEHNISKAIS_APRAKSTS.md)
- [Lietotāja pamācība un Claude pārbaude](docs/LIETOTAJA_PAMACIBA.md)
- [MI žurnāls](uzvednes.md)
- [Prezentācija](docs/Prezentacija.html) darbojas pārlūkā pēc projekta lejupielādes.

Vietne paredzēta mācībām. Kontakti, cenas, saderība un pieejamība ir demonstrācijas dati. Lietojiet tikai izdomātus personas datus.
