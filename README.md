# Havi költségkategorizáló - Csabi háztartási könyveléséhez

## Mit csinál?
A K&H-ból exportált tranzakciós CSV-t beolvassa, és a te teljes kategórialistád
alapján (BEVÉTELEK, MEGTAKARÍTÁSOK, HITELEK, REZSISZÁMLÁK, BIZTOSÍTÁSI DÍJAK/ADÓK,
ÉLELMISZER + NAPI KIADÁSOK, EGYÉB KIADÁSOK, UTAZÁS, GYEREKEK, SZÓRAKOZÁS) egy
kategorizált Excel-fájlt készít:

- **Tranzakciók** lap: minden tétel dátummal, kártyatulajdonossal, partnerrel,
  összeggel és egy **Kategória** oszloppal, ami legördülő listából választható
  (pontosan a te 100+ kategóriád szerepel benne).
  - A biztosan felismerhető tételeket (Netflix, Spotify, ALDI/LIDL/SPAR, MOL
    tankolás, hiteltörlesztések, Kincstár-utalások stb.) automatikusan
    kategorizálja.
  - A bizonytalan találatokat sárgával jelöli, és a "Megjegyzés" oszlopba írja,
    mit érdemes ellenőrizni (pl. "Csabi vagy Erika egészségpénztári befizetése").
  - Amit egyáltalán nem tudott hova tenni, azt üresen hagyja - ott a legördülőből
    kell választanod.
  - A belső, technikai jellegű tételeket (pl. hitelkártya-feltöltés/foglalás
    saját számlák közt) szürkével jelöli és kihagyja az összesítésből.
- **Összesítő** lap: minden kategória összege SUMIF-fel (automatikusan frissül,
  ha a Tranzakciók lapon módosítasz egy kategóriát), csoportonkénti részösszeg,
  és egy ellenőrző sor, hány tétel nincs még kategorizálva.
- **Kategóriák** lap (rejtett): ez a legördülő lista forrása.

## Hogyan használd újra minden hónapban?
1. Töltsd le a következő havi tranzakciós CSV-t a K&H netbankból (ugyanaz a
   formátum, tabulátorral elválasztott mezők).
2. Futtasd:
   ```
   python3 build_xlsx.py uj_havi_export.csv kategorizalt_YYYY-MM.xlsx
   ```
3. Nyisd meg Excelben, nézd át a sárga sorokat, töltsd ki az üreseket a
   legördülőből.
4. Az Összesítő lap automatikusan frissül.

## Ha bővíteni/pontosítani szeretnéd a felismerést
A `rules.py` fájlban vannak a kulcsszó-szabályok (pl. `"NETFLIX" in text ->
"REZSISZÁMLÁK | Netflix"`). Bármikor hozzáadhatsz újakat - pl. ha kiderül, hogy
a "SIMPLEP one" mindig Nóri lovaglás, elég egy sort betenni:
```python
if "SIMPLEP ONE" in text:
    return "GYEREKEK | Nóri lovaglás", ""
```
A `categories.py`-ban van a teljes kategórialista - ha változtatsz a saját
listádon, ott kell frissíteni.

## Fontos, amit érdemes tudnod erről a hónapról
- 291 tranzakcióból 199-et sikerült automatikusan kategorizálni (ebből több
  bizonytalan, sárgával jelölve), 91-et neked kell kézzel besorolnod, 1
  tisztán technikai/belső tétel.
- Két fizetés-forrást azonosítottam mintázat alapján: "IdomSoft Zrt" (Csabi
  fizetése/bónusza) és "THERMO SERVICES KFT" (Erika fizetése) - ezt mindenképp
  ellenőrizd, mert csak a szöveges mintából dolgoztam, nem tudom biztosan, hogy
  ki kinél dolgozik.
- Néhány tétel (pl. "HABGENERALIS 2005 KFT", "SHOX KFT", "Fluffy and Me",
  "Konzolvilág", "G26") nem egyértelmű bolt/szolgáltatás számomra - ezeket
  üresen hagytam, neked kell besorolnod.
  
