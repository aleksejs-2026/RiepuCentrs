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
