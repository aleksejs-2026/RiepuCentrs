# RiepuCentrs lietotāja pamācība

Mācību vietnē izmantojiet tikai izdomātus datus. Konts vajadzīgs tikai administratoram.

## Klients

1. Atveriet **Pierakstīties** vai **Pieteikt riepu maiņu**. Telefonā var atvērt arī izvēlni un izvēlēties **Pieraksts**.
2. Izvēlieties dienu ar īsceļu vai ievadiet datumu un nospiediet **Rādīt laikus**. Izvēlieties zaļo stundu. Serviss pieņem pa vienam auto darba dienās no 09.00 līdz 18.00. Pēdējais sākums ir 17.00.
3. Izvēlieties riepu izmēram atbilstošo pakalpojumu un norādiet izdomātu astoņu ciparu tālruni, piemēram, 20000000. Vārds, auto un komentārs nav obligāti. Nospiediet **Apstiprināt pierakstu** un saglabājiet RC numuru.
4. Lai mainītu vai atceltu pierakstu, nododiet numuru administratoram. Vietne nesūta īsziņas.

## Preces

- Atveriet **Riepas** vai **Diski**, norādiet vajadzīgos filtrus un spiediet **Filtrēt**. Ievadot 4 laukā **Vismaz (gab.)**, redzēsiet preces ar vismaz četrām pieejamām vienībām. Lai noņemtu filtrus, spiediet **Atiestatīt**.
- Sadaļā **Auto izmēri** izvēlieties auto ar atbilstošu gadu un modifikāciju, tad spiediet **Rādīt izmērus**. Rezultāti paredzēti tikai demonstrācijai.
- Preces lapā ievadiet skaitu un spiediet **Pievienot grozam**. Grozā ar **+ Diski** vai **+ Riepas** var pievienot citu preci. Koriģējiet skaitu ar **Mainīt** vai izņemiet preci ar **Izņemt**.
- Ja vajag tikai preces, grozā ievadiet izdomātu tālruni un spiediet **Rezervēt preces**. Rezervācija ir spēkā 24 stundas un neaizņem montāžas laiku.
- Ja vajadzīga arī montāža, izvēlieties **Rezervēt kopā ar riepu maiņu**, aizpildiet pierakstu un pārliecinieties, ka groza izvēles rūtiņa ir atzīmēta. Pēc apstiprināšanas saņemsiet divus numurus. Rezervācijas termiņš ir 24 stundas arī tad, ja montāža paredzēta vēlāk. Montāžas maksa ir atsevišķa.

## Administrators

Atveriet saiti **Administrācija** lapas apakšā un piesakieties ar privāti iestatītajiem datiem. Pārskatā redzamas dienas kopsummas.

| Darbība | Soļi |
|---|---|
| Izveidot vai pārcelt pierakstu | Sadaļā Pieraksti izvēlieties datumu un Skatīt. Spiediet Jauns pieraksts vai Mainīt. Norādiet brīvu laiku un saglabājiet. |
| Atcelt vai pabeigt | Pie pieraksta izvēlieties Atcelt, Pabeigt vai Neieradās un nospiediet Saglabāt. Atcelšana neanulē preču rezervāciju. |
| Slēgt laiku | Sadaļā Pieraksti izvēlieties stundu vai visu dienu un Slēgt. Esošos pierakstus vispirms pārceliet vai atceliet. Atvēršanai lietojiet Atvērt. |
| Pievienot preci | Noliktavā spiediet + Riepas vai + Diski. Aizpildiet parametrus, fizisko daudzumu un cenu par vienību. Atzīmējiet Rādīt katalogā un saglabājiet. |
| Mainīt atlikumu vai cenu | Atrodiet preci pēc nosaukuma, spiediet Rediģēt un saglabājiet jauno vērtību. Paslēpšanai noņemiet Rādīt katalogā. Atlikums nedrīkst būt mazāks par rezervēto skaitu. |
| Rezervēt vai pārdot | Noliktavā izvēlieties Pārdot / rezervēt. Ielieciet preci grozā, ievadiet testa tālruni un spiediet Rezervēt preces vai Pārdot uzreiz. |
| Apstrādāt rezervāciju | Sadaļā Rezervācijas atrodiet numuru. Izvēlieties Pārdot vai Atcelt. Pārdotie pasūtījumi paliek vēsturē. |
| Mainīt pakalpojumu cenu | Sadaļā Cenas ievadiet jaunu pozitīvu summu un spiediet Saglabāt. |
| Beigt darbu | Nospiediet Iziet. |

## Claude savienojums un T2

1. Atveriet publisko vietni. Claude savienotāju sadaļā izvēlieties **Add** un **Add custom connector**. Ievadiet RiepuCentrs un pilno publisko HTTPS adresi ar beigām /mcp. Pabeidziet pievienošanu, pieslēdziet un ieslēdziet savienotāju sarunā. Lokālā adrese 127.0.0.1 attālinātajam Claude neder.
2. Katrai rindai vispirms apskatiet vietni un pierakstiet gaidāmo rezultātu. Lūdziet Claude lietot RiepuCentrs un veikt jaunu rīka izsaukumu. Salīdziniet rezultātus un aizpildiet T2.
3. Saglabājiet katru ekrānuzņēmumu mapē docs/ekranuznemumi ar attiecīgo numuru. Redzamam jābūt jautājumam, rīka izsaukumam un atbildei. Nerādiet piekļuves datus.

| Fails | Jautājums un darbība |
|---|---|
| 1.png | Kad 23.12.2026. ir brīvs laiks riepu maiņai? Izvēlieties datumu ar brīvu laiku. |
| 2.png | Cik maksā četras ziemas riepas 205/55 R16? Pārbaudiet katra modeļa vienības cenu reiz četri. |
| 3.png | Vai ir pieejami R17 diski ar skrūvju izvietojumu 5×112? Salīdziniet pieejamos skaitus. |
| 4.png | Aizņemiet vienu brīvu stundu vietnē un vārds vārdā atkārtojiet pirmo jautājumu. Šai stundai jāpazūd. |
| 5.png | Vai ir riepas ar modeli XYZ000? Pārbaudiet, ka katalogā nav šāda modeļa. |

Ja datums pagājis, abos jautājumos un darba lapā ievadiet vienu un to pašu nākotnes darba dienu.

## Ja kaut kas nedarbojas

- Aizņemts laiks vai nepietiekams skaits nozīmē, ka jāatjaunina atlase. Pēc kļūdas atgriezieties un pārbaudiet faktisko pieejamību.
- Ja sesija beigusies, atveriet formu no jauna. Ja nepieciešams, piesakieties vēlreiz.
- Ja Claude neatbild, atveriet sākumlapu, uzgaidiet servera palaišanu un pārbaudiet domēnu un ceļu /mcp. Parasta pārlūka GET atbilde viena pati nepārbauda MCP. Lietojiet README norādīto testa klientu.
- [Claude savienotāju pamācība](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp)
