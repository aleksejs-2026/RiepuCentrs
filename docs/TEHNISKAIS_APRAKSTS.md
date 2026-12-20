# RiepuCentrs. Tehniskais apraksts

## Uzbūve

```mermaid
flowchart TD
    K[Klienta pārlūks] --> F[FastAPI un Jinja2]
    A[Administratora pārlūks] --> F
    C[Claude] --> M[MCP /mcp]
    F --> L[Python funkcijas]
    M -->|Tikai lasīšana| L
    L --> D[(SQLite lokāli vai libSQL Turso mākonī)]
```

Uvicorn palaiž vienu ASGI lietotni. main.py apstrādā formas un izveido HTML lapas. Vietnes stils ir lokāls CSS, izvēlne un cenas pārrēķins izmanto JavaScript. MCP serveris izmanto Python SDK un bezstāvokļa Streamable HTTP. Lietotne neveic maksas pieprasījumus Claude API. Claude pats izsauc servera rīkus.

## Dati un saites

| Tabula | Loma un saites |
|---|---|
| services | Riepu maiņas veids un cena centos |
| appointments | Datums, stunda, klienta dati un statuss. service_id atsaucas uz services.id |
| blocked_slots | Slēgtā laika atslēga ir datums un stunda |
| products | Veids, zīmols, modelis, diametrs, cena centos, fiziskais atlikums un redzamība |
| tires | Vienas preces riepas parametri. product_id ir gan primārā, gan ārējā atslēga |
| rims | Tā pati saite diskam, glabā arī PCD, ET, DIA un materiālu |
| vehicles | Auto marka, modelis, gads un modifikācija |
| vehicle_sizes | vehicle_id piesaista izmēru komplektu auto. Katalogu atlasa pēc parametriem |
| reservations | Tālrunis, laiki, statuss un neobligāta unikāla saite ar pierakstu |
| reservation_items | Savieno pasūtījumu ar preci, saglabā skaitu un cenu pasūtījuma brīdī |
| admins | Administratora vārds un scrypt jaucējvērtība ar individuālu sāli |

Ārējās atslēgas aizsargā saistītos ierakstus. Preci var paslēpt, saglabājot pasūtījumu vēsturi. Sākuma komplektā ir 20 riepu un 15 disku varianti, 15 automobiļi, pieci pakalpojumi, desmit pieraksti un piecas rezervācijas. seed.py pārbauda pakalpojumu tabulu pirms sākotnējo datu ievietošanas.

## Pieraksts un preces

booking.py izmanto Europe/Riga laiku. Darba dienā ir deviņas stundas, sākot no 09.00 līdz 17.00 ieskaitot. Servers atkārtoti pārbauda datumu, laiku, pakalpojumu un tālruni. Apstiprinājums ir tūlītējs. Daļējs unikālais indekss one_booking aizliedz otru neatceltu ierakstu tajā pašā stundā. Atceļot pierakstu, nākotnes laiks atkal kļūst pieejams.

catalog.py atņem no fiziskā atlikuma aktīvo rezervāciju vienības. Laikus glabā Unix sekundēs. Pēc 86 400 sekundēm rezervācija vairs nesamazina pieejamību. Nav nepieciešams fona process. orders.py pārdošanas brīdī samazina fizisko atlikumu un maina statusu. Statusa pārbaude novērš atkārtotu pārdošanu. Pasūtījums un montāža ir atsevišķi pakalpojumi. Tos var izveidot vienā transakcijā, bet vēlāk katru atceļ atsevišķi.

Lokāli db.py izmanto Python sqlite3 un serviss.db. Render vidē tas ar libsql draiveri pieslēdzas tieši Turso Cloud datubāzei. libSQL ir SQLite atzars. Sākuma datus ievieto grupās, katrai tabulai nosūtot vienu INSERT komandu.

db.py pirms rakstīšanas izpilda BEGIN IMMEDIATE. Ja kāda pārbaude neizdodas, rollback atceļ visu izmaiņu kopu. Pretējā gadījumā commit to saglabā. Pārlūka grozs pats par sevi preci nerezervē.

## MCP rīki

| Nosaukums | Ievade | Atbilde |
|---|---|---|
| brivie_laiki | datums GGGG-MM-DD | Brīvo stundu sākumi Rīgas laikā |
| meklet_riepas | Piemēram, platums 205, profils 55, diametrs 16, sezona Ziemas, skaits 4 | Modeļi, izmēri, pieejamais skaits, vienības un kopējā cena EUR |
| meklet_diskus | Piemēram, diametrs 17, pcd 5x112, et 49 | Atbilstošie diski un cenas |
| auto_izmeri | Marka, modelis, gads vai modifikācija | Mācību datubāzes izmēri |
| pakalpojumu_cenas | Nav parametru | Riepu maiņas cenas par komplektu |

Abu preču rīku parametri meklejums un cena_lidz ļauj meklēt modeli un ierobežot vienības cenu. Ja nav rezultātu, atbildē ir tukšs saraksts un teksts “Nekas nav atrasts.”. Rīkiem nav patvaļīgu SQL komandu, klientu kontaktu vai rakstīšanas operāciju. MCP un lapas izmanto vienas un tās pašas funkcijas.

## Drošība

Formu POST pieprasījumiem pārbauda CSRF marķieri un administrācijas darbībām arī sesiju. Parakstītā sīkdatnē nav paroles vai tālruņa. Render vidē tai vajadzīgs HTTPS. SQL vaicājumi izmanto parametrus. Administratora sākotnējo paroli nolasa no privātas vides un datubāzē glabā scrypt rezultātu. Mainot paroli, nomainiet arī SESSION_SECRET un pārstartējiet lietotni. Piekļuves datus lektoram nododiet privāti.

## Palaišana un publicēšana

1. Lokālo vidi sagatavojiet pēc [README](../README.md). Izpildiet pytest un pārbaudiet grozu pārlūkā. Lokālā un mākoņa datubāze ir atsevišķas. Pirmās palaišanas laikā katra iegūst savus testa datus.
2. Atveriet [Turso](https://app.turso.tech/), izvēlieties bezmaksas plānu un izveidojiet tukšu datubāzi `riepucentrs` ar **libSQL** dzinēju. Otram dzinējam (Turso Database) vajadzīgs cits draiveris. Ja izmantojat Turso CLI, komanda ir `turso db create riepucentrs` bez parametra `--tursodb`. Izvēlieties reģionu tuvu Render servisam.
3. Datubāzes adresi iegūstiet ar `turso db show riepucentrs --url`. Šai datubāzei izveidojiet lasīšanas un rakstīšanas piekļuves marķieri ar `turso db tokens create riepucentrs` vai Turso panelī. Glabājiet to privāti. Render sadaļā New izvēlieties Blueprint un piesaistiet GitHub repozitoriju ar render.yaml. Pārbaudiet Free plānu. Iestatiet TURSO_DATABASE_URL (adrese ar libsql://), TURSO_AUTH_TOKEN (tikai marķieris), ADMIN_USER un ADMIN_PASSWORD (vismaz 12 rakstzīmes). Blueprint ģenerē SESSION_SECRET. Manuālam Web Service ievadiet arī nejaušu SESSION_SECRET ar vismaz 32 rakstzīmēm. Būvēšanai izmantojiet `python -m pip install -r requirements-render.txt`, palaišanai `python -m uvicorn main:app --host 0.0.0.0 --port $PORT`.
4. Izvietojiet projektu. Render vietējais disks ir īslaicīgs, tāpēc kods bez abiem Turso mainīgajiem atsakās sākt darbu. Pirmā palaišana izveido tabulas un sākuma datus. Vietējie ieraksti netiek augšupielādēti. MCP atļauto resursdatoru sarakstā iekļauj RENDER_EXTERNAL_HOSTNAME. Pielāgotam domēnam jāpapildina saraksts.
5. Atveriet publisko HTTPS sākumlapu un /health. Izveidojiet pārbaudes pierakstu un piefiksējiet numuru. Render pārstartējiet servisu. Tajā pašā datumā pārbaudiet numuru administrācijā un aizņemto laiku vietnē. Izsauciet `python check_mcp.py https://HOST/mcp`, HOST aizstājot ar īsto domēnu. Atkārtojiet pārbaudi Claude.
6. Pirms aizstāvēšanas atveriet vietni iepriekš. Pēc dīkstāves bezmaksas serviss var mosties lēni. Pārbaudiet pieejamību līdz vērtējuma saņemšanai.

## Ierobežojumi

Mācību piemērs vienam postenim bez svētku kalendāra, īsziņām, maksājumiem vai publiskas klienta identitātes pārbaudes. Kontakti un saderība ir fiktīvi. Sākumlapa meklē tuvāko laiku 90 dienās. Pašreizējā atlase paredzēta mazam katalogam. Publiskai komercdarbībai būtu vajadzīga aizsardzība pret masveida pieteikumiem un pārbaudīts saderības avots.

Lokāli pārbaudīts sqlite3 fails, libSQL draiveris ar testa failu un MCP HTTP savienojums. Pēc publicēšanas jāpārbauda attālinātās transakcijas un datu saglabāšanās pēc Render pārstartēšanas.

[Render Free](https://render.com/docs/free) · [Render Blueprint](https://render.com/docs/blueprint-spec) · [Turso Cloud](https://docs.turso.tech/cloud/quickstart) · [Python libSQL](https://docs.turso.tech/sdk/python/quickstart)
