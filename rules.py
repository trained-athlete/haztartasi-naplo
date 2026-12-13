# -*- coding: utf-8 -*-
"""
Szabály-alapú kategorizáló. A classify_row(row) függvény minden CSV sorra
megpróbál kategóriát javasolni "Csoport | Kategória" formában.

Ha nem talál biztos szabályt -> üres string (ezt majd Csabi tölti ki a
legördülő listából), és egy "megjegyzés" mezőben jelezzük, miért bizonytalan.
"""


def classify_row(row):
    """
    row: dict a CSV sorból, az eredeti magyar oszlopnevekkel.
    Visszatér: (kategória_címke, megjegyzés) - a címke lehet "" ha nincs biztos találat.
    """
    partner = str(row.get("partner elnevezése") or "")
    comment = str(row.get("közlemény") or "")
    acct = str(row.get("könyvelési számla elnevezése") or "")
    tipus = str(row.get("típus") or "")
    text = f"{partner} {comment} {acct}".upper()
    try:
        amount = float(str(row.get("összeg") or "0").replace(",", "."))
    except ValueError:
        amount = 0.0

    note = ""

    # ---------- Belső / semleges tételek (nem igényelnek besorolást) ----------
    if "HITELKÁRTYA TÖRLESZTÉS" in text and "K&H MASTERCARD" in text:
        return "HITELEK | Hitelkártya", "Saját számláról hitelkártyára utalás (belső mozgás)"
    if tipus.strip().lower().startswith("bankkártya tranzakció - foglalás") and partner.strip().upper() in ("SIMON CSABA", "BALOGH ERIKA"):
        return "(BELSŐ TÉTEL)", "Kártyafoglalás/felszabadítás - technikai tétel, nincs szükség kategóriára"

    # ---------- Hitelek ----------
    if "0214JIE" in text or "0214LAE" in text:
        return "HITELEK | Hiteltörlesztések - lakáshitel (LAE+JIE)", ""
    if "0214LCN1000204823" in text:
        return "HITELEK | Hiteltörlesztések - lakáshitel állami (LCN1000204823)", ""

    # ---------- Bevételek ----------
    if "IDOMSOFT" in text:
        if amount > 500000:
            return "BEVÉTELEK | Csabi fizetés", ""
        else:
            return "BEVÉTELEK | Csabi BONUS", "Ellenőrizd: lehet bónusz vagy nettó korrekció is"
    if "THERMO SERVICES" in text or "BER/FIZETES" in text:
        return "BEVÉTELEK | Erika fizetés", "Csak 1 tétel található a vizsgált időszakban - ellenőrizd, nem hiányzik-e a másik havi fizetés"
    if "KINCSTÁR(K07)" in text or "KINCSTAR(K07)" in text:
        return "BEVÉTELEK | Családi pótlék", ""
    if "GONDOSKODAS EGESZSEG" in text or "GONDOSKODAS EGÉSZSÉG" in text:
        return "BEVÉTELEK | EP visszatérítés", "Ellenőrizd: EP visszatérítés vagy munkáltatói EP befizetés"
    if "SZÁMLACSOMAG DÍJ VISSZATÉRÍTÉS" in text or "CSOMAGDÍJ VISSZATÉRÍTÉS" in text:
        return "REZSISZÁMLÁK | Bankköltségek", "Bankköltség jóváírás/visszatérítés"
    if "HARSÁNYI ZOLTÁN" in text or "SZARDÍNIA" in text or "SZARDINIA" in text:
        return "SZÓRAKOZÁS | Csabi - motoros túra", "Bevétel Harsányi Zoltántól, valószínűleg közös motortúra elszámolása - ellenőrizd"
    if "BALOGH SÁNDOR" in text and "NETFLIX" in text:
        return "REZSISZÁMLÁK | Netflix", "Bejövő térítés a Netflix-előfizetés megosztásáért"
    if "BALOGHERIKA" in text.replace(" ", "") and amount > 0:
        return "BEVÉTELEK | Egyéb bevételek (MÁK, eladások)", "MÁK kiutalások"

    # ---------- Megtakarítások ----------
    if "MAGYAR ÁLLAMKINCSTÁR" in text or "MAGYAR ALLAMKINCSTAR" in text:
        if "BALÁZS" in text or "BALAZS" in text:
            return "MEGTAKARÍTÁSOK | Kincstár - Balázs", ""
        if "NÓRA" in text or "NORA" in text or "NÓRI" in text:
            return "MEGTAKARÍTÁSOK | Kincstár - Nóri", ""
        return "MEGTAKARÍTÁSOK | Kincstár - Balázs", "Ellenőrizd, kinek szól (Balázs/Nóri)"
    if "WEBKINCSTAR" in text:
        return "MEGTAKARÍTÁSOK | Kincstár - Csabi", "Ellenőrizd, kinek a Kincstár-számlájára megy (Csabi/Erika)"
    for num in ("3424", "6181", "4048", "8648"):
        if f"REVOLUT {num}" in text:
            return "MEGTAKARÍTÁSOK | revolut Csabi - 3424, 6181, 4048, 8648", ""
    for num in ("9864", "2677"):
        if f"REVOLUT {num}" in text:
            return "MEGTAKARÍTÁSOK | revolut Erika - 9864, 2677", ""
    if "ETORO" in text:
        return "MEGTAKARÍTÁSOK | etoro", ""
    if "PATRIA FINANCE" in text or "TBSZ" in text:
        return "MEGTAKARÍTÁSOK | TBSZ (Patria Finance)", ""
    if "LIGHTYEAR" in text:
        return "MEGTAKARÍTÁSOK | Lightyear", ""
    if "GONDOSKODASNYU" in text:
        return "MEGTAKARÍTÁSOK | Csabi - nyugdíjpénztár", "Ellenőrizd: Csabi vagy Erika nyugdíjpénztári befizetése"

    # ---------- Rezsi / előfizetések ----------
    if "VODAFONE" in text:
        return "REZSISZÁMLÁK | Vodafone - Csabi+Nóri+Erika", "Ellenőrizd, melyik Vodafone-előfizetés (család vagy E.szülők)"
    if "TELEKOM" in text:
        return "REZSISZÁMLÁK | Telekom - Csabi+Nóri+Balázs+Era", ""
    if "DIGI " in text or text.strip().endswith("DIGI") or "SIMPLEP D-UGYFELKAPU" in text:
        return "REZSISZÁMLÁK | Digi (internet+TV)", ""
    if "MVM NEXT" in text or "ELMŰ" in text or "ELMU" in text:
        return "REZSISZÁMLÁK | ELMŰ", ""
    if "FOGAZ" in text:
        return "REZSISZÁMLÁK | FOGAZ", ""
    if "MULTIALARM" in text:
        return "REZSISZÁMLÁK | MULTIALARM", ""
    if "NETFLIX" in text:
        return "REZSISZÁMLÁK | Netflix", ""
    if "DISNEY" in text:
        return "REZSISZÁMLÁK | Disney+", ""
    if "PRIME VIDEO" in text or "AMAZON PRIME" in text:
        return "REZSISZÁMLÁK | Prime video", ""
    if "HBO" in text:
        return "REZSISZÁMLÁK | HBO Max", ""
    if "KULCS.HVG.HU" in text:
        return "REZSISZÁMLÁK | HVG előfizetés", ""
    if "TV2PLAY" in text:
        return "REZSISZÁMLÁK | TV2play", ""
    if "SWEET TV" in text or "SWEETTV" in text:
        return "REZSISZÁMLÁK | Sweet tv", ""
    if "SPOTIFY" in text:
        return "REZSISZÁMLÁK | Spotify", ""
    if "LINKEDIN" in text:
        return "REZSISZÁMLÁK | LinkedIN Learning", ""
    if "GYMNASTICMETHOD" in text:
        return "REZSISZÁMLÁK | Gymnasticmethod", ""
    if any(k in text for k in ("K&H MOBILINFO", "TRANZAKCIÓS KÖLTSÉG", "SZÁMLACSOMAG", "HAVI SMS", "KAMATADÓ", "MOBILINFO ÜZENETDÍJ", "ÉVES KÁRTYADÍJ")) or "Csomagdíj visszatérítés" in tipus:
        return "REZSISZÁMLÁK | Bankköltségek", ""
    if "VOIZ" in text:
        return "REZSISZÁMLÁK | Voiz - hangoskönyv Csabi", "Ellenőrizd: Csabi vagy Erika Voiz-előfizetése"
    if "MEDIUM" in text:
        return "REZSISZÁMLÁK | MEDIUM előfizetés", ""
    if "DUOLINGO" in text:
        return "REZSISZÁMLÁK | Duolingo előfizetés", ""
    if "ALMÁSSY" in text or "GERINCKONCEPCI" in text:
        return "REZSISZÁMLÁK | Gerincklub - Almássy Csilla", ""
    if "KORTALANUL" in text:
        return "REZSISZÁMLÁK | Kortalanul VIP bázis", ""
    if "GOOGLE" in text and ("STORAGE" in text or "ONE" in text):
        return "REZSISZÁMLÁK | Google extra storage", ""
    if "APPLE.COM/BILL" in text:
        return "REZSISZÁMLÁK | Apple storage - Csabi", "Ellenőrizd: lehet Apple storage (Csabi/Nóri/Erika) vagy App Store vásárlás is"
    if "AWMN LIFESTYLE" in text or " AWC" in text:
        return "REZSISZÁMLÁK | Erika klubtagság - AWC", ""
    if "PERPLEXITY" in text:
        return "REZSISZÁMLÁK | AI előfizetés (Perplexity)", ""
    
    # ---------- Biztosítás / adó ----------
    if "K&H BIZTOSITO" in text:
        return "BIZTOSÍTÁSI DÍJAK/ADÓK | Lakásbiztosítás", "Ellenőrizd: lehet Lakásbiztosítás, Autó Casco vagy Életbiztosítás is"
    if "SZOCIÁLIS HOZZÁJÁRULÁSI ADÓ" in text or " SZJA" in text or text.strip() == "SZJA":
        return "BIZTOSÍTÁSI DÍJAK/ADÓK | SZJA", ""
    if "KGFB" in text:
        return "BIZTOSÍTÁSI DÍJAK/ADÓK | Autó KGFB", ""
    if "CASCO" in text:
        return "BIZTOSÍTÁSI DÍJAK/ADÓK | Autó Casco", ""
    if "GÉPJÁRMŰADÓ" in text or "GEPJARMUADO" in text:
        return "BIZTOSÍTÁSI DÍJAK/ADÓK | Gépjárműadó - autó", "Ellenőrizd: autó vagy motor adója"

    # ---------- Élelmiszer / napi kiadás ----------
    if any(k in text for k in ("ALDI", "LIDL", "SPAR ", "TESCO", "COOP", "UNISHOP", "BIOEGESZSEG", "AUCHAN", "MANNA ABC", "EURO CSEMEGE", "MAGYAR HENTES", "PENNY MARKET", "SP ROAST WEBSHOP", "MA'TYA'S CSEME", "MA TYA S", "BIOTECHUSASHOP", "LIPO TI")):
        return "ÉLELMISZER + NAPI KIADÁSOK | Bevásárlások", ""
    if "DM 386" in text or "ROSSMANN" in text:
        return "ÉLELMISZER + NAPI KIADÁSOK | Háztartási költségek + drogéria", ""
    if any(k in text for k in ("SUSHI POP", "PASTA. APALY", "MENZA-WEBCIM", "GELATO", "EGÉSZSÉGKONYHA", "MASINÁS VENDÉGLÖ", "MASINAS VENDEGLO", "BOCSIVIKI")):
        return "ÉLELMISZER + NAPI KIADÁSOK | Ebéd Erika és Csabi", ""
    if any(k in text for k in ("WOLT", "FOODORA", "NETPINCÉR", "NETPINCER", "BEREKGYROS")):
        return "ÉLELMISZER + NAPI KIADÁSOK | Egyéb ételrendelések", ""
    if "VIDAMVASAR PATIKA" in text:
        return "EGYÉB KIADÁSOK | Egészség (orvos, gyógyszerek)", "Ellenőrizd: gyógyszer vagy vitamin"

    # ---------- Egyéb kiadás ----------
    if any(k in text for k in ("OBI 0", "RAUKER", "ONTOZOTECHNIKA", "O NTO ZE")):
        return "EGYÉB KIADÁSOK | Lakás + Kert", ""
    if "GONDOSKODASEGE" in text:
        return "EGYÉB KIADÁSOK | Csabi - egészségpénztár", "Ellenőrizd: Csabi vagy Erika egészségpénztári befizetése"
    if "PREMIUMEP" in text:
        return "EGYÉB KIADÁSOK | EP-i kártyával fizetett tételek", ""
    if any(k in text for k in ("H&M", "MOHITO", "TEZENIS", "PEPCO", "DEICHMANN", "HA DA HASZNA", "BERSHKA", "SHEIN", "HEAVY TOOLS", "PUMA", "PRIMARK", "DECATHLON")):
        return "EGYÉB KIADÁSOK | Öltözködés", "Ellenőrizd: felnőtt (Öltözködés) vagy gyerek (Nóri/Balázs öltözködés) ruhavásárlás"
    if any(k in text for k in ("SZITAKOTO", "IMPRESSO.HU")):
        return "EGYÉB KIADÁSOK | Könyvek, újságok, posta, fotókönyv", ""
    if "UNICEF" in text:
        return "EGYÉB KIADÁSOK | Adakozás", ""
    if "Goldgruber Katalin" in text:
        return "EGYÉB KIADÁSOK | Sport", ""
    if "MoveMentally" in text:
            return "EGYÉB KIADÁSOK | Sport", ""
    if any(k in text for k in ("VERTEBRA", "therapy4u")):
        return "EGYÉB KIADÁSOK | Gyógytorna",""
    if any(k in text for k in ("zooplus")):
            return "EGYÉB KIADÁSOK | Füles kiadásai",""
        

    # ---------- Utazás ----------
    if " MOL " in f" {text} " or text.startswith("MOL") or " MOL" in text:
        return "UTAZÁS | Üzemanyag - autó", "Ellenőrizd: autó vagy motor tankolása"
    if "BUDAPESTGO" in text:
        return "UTAZÁS | Tömegközlekedés", ""
    if any(k in text for k in ("EASYPARK", "PARKOLO", "PARKOLÓ")):
        return "UTAZÁS | Parkolás", ""
    if "AUTOPALYA" in text or "AUTÓPÁLYA" in text or "AUTOPÁLYA" in text:
        return "UTAZÁS | Autópályadíjak", ""
    if "IVANICS MOTOR" in text:
        return "UTAZÁS | Motoros költségek, szervizdíjak", ""

    # ---------- Gyerekek ----------
    if "SYLVESTER" in text or "REFORMÁTUS GIMNÁZIUM" in text:
        return "GYEREKEK | Balázs iskolai költségek (osztálypénz,kirándulás,verseny,tábor)", ""

    # ---------- Szórakozás ----------
    if "KONZOLVILÁG" in text or "KONZOLVILAG" in text:
        return "SZÓRAKOZÁS | Balázs", ""
    if "MOZI" in text:
        return "SZÓRAKOZÁS | családi kirándulás+szórakozás", ""

    return "", note
