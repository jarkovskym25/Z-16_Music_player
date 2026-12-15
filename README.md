# MUSIC PLAYER – Uživatelská příručka

## 1. O programu

Music Player je jednoduchý hudební přehrávač vytvořený v Pythonu. Umožňuje načítat hudební soubory, přehrávat skladby, vyhledávat v knihovně a vytvářet vlastní playlisty.

## 2. Požadavky

Přehrávač podporuje tyto formáty hudebních souborů:

- MP3
- WAV
- OGG

Pro správné fungování přehrávání je potřeba mít v počítači dostupné zvukové výstupní zařízení, například reproduktory nebo sluchátka.

## 3. Instalace a spuštění

### Spuštění pomocí Pythonu

Pokud spouštíte program ze zdrojového kódu, je potřeba mít nainstalovaný Python.

1. Stáhněte si soubory programu.
2. Otevřete příkazový řádek ve složce programu.
3. Nainstalujte potřebné knihovny:

   ```bash
   py -m pip install pygame mutagen
   ```

4. Spusťte přehrávač příkazem:

   ```bash
   py music_player_opraveny.py
   ```

Pokud používáte připravenou verzi programu ve formátu `.exe`, stačí spustit soubor programu.

## 4. Ovládání přehrávače

### Načtení hudby

1. Klikněte na tlačítko **Načíst složku**.
2. Vyberte složku, ve které máte uloženou hudbu.
3. Program automaticky vyhledá podporované hudební soubory.
4. Nalezené skladby se zobrazí v seznamu.

Při prvním spuštění program automaticky zkontroluje také složku `songs`, pokud se nachází ve složce programu.

### Přehrávání skladeb

- **Přehrát** – spustí vybranou skladbu.
- **Pauza** – pozastaví přehrávání.
- **Pokračovat** – pokračuje v pozastaveném přehrávání.
- **Stop** – zastaví přehrávání.
- **Předchozí** – přehraje předchozí skladbu.
- **Další** – přehraje následující skladbu.

Skladbu lze spustit také dvojitým kliknutím na její název v seznamu.

### Vyhledávání

Do pole **Vyhledávání** napište název skladby nebo jeho část.

Seznam se automaticky upraví podle zadaného textu.

### Nastavení hlasitosti

Pomocí posuvníku **Hlasitost** můžete upravit hlasitost přehrávání.

### Opakování skladby

Zaškrtnutím možnosti **Opakovat skladbu** zapnete opakované přehrávání aktuální skladby.

## 5. Playlisty

Přehrávač umožňuje ukládat a znovu načítat playlisty ve formátu M3U.

### Uložení playlistu

1. Načtěte hudební soubory.
2. Klikněte na **Uložit playlist**.
3. Vyberte umístění a název souboru.
4. Playlist se uloží ve formátu `.m3u`.

### Otevření playlistu

1. Klikněte na **Otevřít playlist**.
2. Vyberte uložený soubor `.m3u`.
3. Program načte dostupné skladby do seznamu.

## 6. Informace o skladbě

Po spuštění skladby se zobrazí dostupné informace:

- Název skladby
- Interpret
- Délka skladby

Tyto údaje se načítají z hudebního souboru. Pokud informace nejsou v souboru uložené, program použije název souboru a zobrazí neznámého interpreta.

## 7. Řešení problémů

### Přehrávač nehraje hudbu

Zkontrolujte:
- Zda jsou reproduktory nebo sluchátka správně připojené.
- Zda je ve Windows vybrané správné zvukové výstupní zařízení.
- Zda funguje zvuk i v jiných programech.
- Zda používáte podporovaný formát souboru.

### Chyba „No audio device found“

Tato chyba znamená, že program nedokázal najít dostupné zvukové zařízení.

Řešení:
1. Otevřete Nastavení Windows.
2. Vyberte **Systém → Zvuk**.
3. Zkontrolujte vybrané výstupní zařízení.
4. Ověřte, že zařízení funguje.
5. Restartujte přehrávač.

### Skladby se nezobrazují

Zkontrolujte, zda vybraná složka obsahuje soubory ve formátu MP3, WAV nebo OGG.

## 8. Ukončení programu

Přehrávač ukončíte zavřením hlavního okna pomocí tlačítka **X**.

Program při ukončení zastaví přehrávání a uvolní zvukové prostředky.

---

**Music Player**

Užijte si poslech hudby!
