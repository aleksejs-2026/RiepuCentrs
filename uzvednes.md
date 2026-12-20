# MI izmantošanas žurnāls

Uzdevumi pārstāstīti latviski. Koda un dokumentācijas izstrādē izmantots ChatGPT ar Codex. Lektora parauga kods nav kopēts.

1. Izanalizē noslēguma darba prasības. Salīdzini ar servisu, kur stundā pieņem vienu klientu. Izvēlēta 4. tēma.
2. Sagatavo plānu latviešu vietnei ar darba dienām bez pārtraukuma, jauniem produktiem, cenu par vienību, tūlītēju pierakstu, SQLite, Render Free un vismaz astoņiem izmaiņu posmiem.
3. Sāc īstenot saskaņotās funkcijas. Klientu datus demonstrācijai izdomā.

## Darba posmi un MI loma

- Tēmas apspriešana. Lietotājs noteica vienu darba posteni, laiku 9–18 bez pārtraukuma un cenu par gabalu. Aģents piedāvāja 24 stundu rezervāciju un piecus lasīšanas rīkus.
- Izstrādes sākšana. Pēc lietotāja norādes sākt darbu aģents uzrakstīja shēmu, Python loģiku, latviešu veidnes un mobilā skata stilus. Attēlu ģenerators izveidoja auto un divu produktu ilustrācijas.
- Pārbaude. Aģents izmantoja pytest, pārlūku un Python MCP klientu. Pārbaudīja divu klientu vienlaicīgus pieprasījumus, pasūtījumu un pieraksta atcelšanu, kā arī sagatavoja dokumentāciju. Claude ekrānuzņēmumi jāiegūst atsevišķi.

## Konstatētās MI kļūdas

| Kas bija nepareizi | Kā to pamanīja | Labojums |
|---|---|---|
| Aģents sākotnēji sadalīja abu preču attēlu tieši uz pusēm. Riepas malā palika daļa diska. | Chromium 390 px skatā blakus riepai bija redzama sveša mala. | Mainīja abu attēlu izgriezumus un atkārtoti pārbaudīja skatu. |
| Groza saite sākumā atzīmēja rezervācijas izvēli, bet datuma maiņa nepārsūtīja cart parametru. | Veidnes pārbaudē datuma saitei un formai trūka šī parametra. | Pievienoja parametru abām vietām. Pārlūkā pēc datuma maiņas saglabāja vienlaikus pierakstu un 806 € pasūtījumu. |
| Filtru pārbaude ignorēja skaitlisko ET vērtību 0. | Koda pārskatā redzēja, ka Python nosacījums nulli uztver kā aplamu. | Tagad izlaiž tikai None un tukšu virkni. |
| Aģents darba lapas 4. jautājuma tekstu novietoja uz tabulas līnijas. | Pēc PDF renderēšanas bija redzama pārklāšanās. | Pārvietoja tekstu augstāk un atkārtoti pārbaudīja PDF. |

## Izvietošanas plāna maiņa

Lietotājs ziņoja, ka SQLite Cloud nepieņem jaunus lietotājus. MI iepriekš bija ieteicis šo pakalpojumu, paļaujoties uz cenu lapu. Pakalpojuma sniedzēja [paziņojums](https://blog.sqlite.ai/sqliteai-is-joining-akamai) apstiprināja reģistrācijas slēgšanu. Vietējā versija turpina izmantot SQLite. Render konfigurācijā pievienots Turso Cloud libSQL savienojums. Lokālajā pārbaudē izmantots īstais libSQL draiveris ar pagaidu failu, bez piekļuves attālinātai datubāzei.

## Claude pārbaude. T2 2. rinda

Pirmajā pieprasījumā par 205/55 R16 ziemas riepām Claude rīkam `meklet_riepas` nosūtīja `skaits = 50`, lai gan vajadzēja cenu par četrām riepām. Rīks atlasa preces, kuru atlikums ir vismaz pieprasītais skaits. Tāpēc Claude atrada tikai Michelin Alpin 7 un izlaida Nokian Snowproof 2, jo noliktavā bija 20 šī modeļa riepu. Kļūdu atklājām, salīdzinot kataloga rezultātus ar rīka pieprasījumu un atkārtojot izsaukumu ar abām vērtībām.

Precizētā uzvedne:

> Izmantojot RiepuCentrs MCP servera rīku meklet_riepas, atrodi visas pieejamās ziemas riepas ar izmēru 205/55 R16. Izmanto parametru skaits = 4. Parādi visus atrastos modeļus, pieejamo daudzumu noliktavā, cenu par vienu riepu un kopējo cenu par četrām riepām.

[Atkārtotais izsaukums](docs/ekranuznemumi/2.png) sakrita ar katalogu. Četras Michelin Alpin 7 riepas maksāja 360,00 € (4 × 90,00 €), bet četras Nokian Snowproof 2 riepas maksāja 430,00 € (4 × 107,50 €).

## Claude pārbaude. T2 3. rinda

> Izmantojot RiepuCentrs MCP servera rīku meklet_diskus, atrodi visus pieejamos R17 diskus ar skrūvju izvietojumu 5x112. Izmanto parametru skaits = 1. Norādi katra diska ražotāju, modeli, tehniskos parametrus, pieejamo daudzumu noliktavā un cenu par vienu disku.

[Claude atbildē](docs/ekranuznemumi/3.png) visu trīs preču nosaukumi, parametri, daudzumi un cenas sakrita ar katalogu. Claude piebilda, ka OZ Racing modelis nav norādīts. Demonstrācijas datos ražotājs ir OZ un modelis ir Racing. Rīks abus laukus apvieno vienā nosaukumā, tāpēc no tā atbildes nevar droši noteikt robežu starp ražotāju un modeli.

## Claude pārbaude. T2 1. un 4. rinda

Abas reizes Claude saņēma vienu un to pašu jautājumu.

> Izmantojot RiepuCentrs MCP serveri, noskaidro, kādi brīvie laiki ir pieejami riepu maiņai 2026. gada 23. decembrī.

[Pirmajā reizē](docs/ekranuznemumi/1.png) rīks `brivie_laiki` uzrādīja sešus brīvos laikus (09:00, 11:00, 12:00, 14:00, 15:00 un 17:00). [Atkārtotajā pārbaudē](docs/ekranuznemumi/4.png) pēc pieraksta izveides plkst. 14:00 palika pieci brīvie laiki. Vietnes kalendārā 14:00 bija atzīmēts kā aizņemts. Pārējie laiki abās atbildēs sakrita.

## Claude pārbaude. T2 5. rinda

> Izmantojot RiepuCentrs MCP servera rīku meklet_riepas, pārbaudi, vai noliktavā ir pieejamas riepas ar modeli XYZ000. Ja šādas riepas nav atrastas, skaidri norādi, ka tās datubāzē nav atrodamas.

[Claude izsaukumā](docs/ekranuznemumi/5.png) rīks saņēma meklējumu XYZ000 un parametru `skaits = 10`. Rīks atgrieza tukšu sarakstu un paziņojumu “Nekas nav atrasts.”. Tā kā daudzuma filtrs varētu izslēgt preces ar mazāku atlikumu, rezultātu papildus pārbaudījām katalogā bez skaita filtra un attālinātajā MCP serverī ar `skaits = 1`. Arī tad nebija neviena atbilstoša ieraksta.
