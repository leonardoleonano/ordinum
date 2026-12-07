# -*- coding: utf-8 -*-
import os
import re
import sys
import shutil
import hashlib
from datetime import datetime
from pathlib import Path

# Forza l'output del terminale in UTF-8
if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if sys.stderr.encoding != "utf-8":
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# === CONFIGURAZIONE ===
DOWNLOADS_DIR = Path(r"C:/Users/leona/Downloads")
DRY_RUN = True  # Imposta su False per spostare realmente i file
SALVA_LOG = True
LOG_FILE = DOWNLOADS_DIR / "anteprima_riordino.txt"

# === REGOLE SEMANTICHE (Priorità dall'alto verso il basso) ===
# Formato: ("Percorso_Cartella_Destinazione", r"pattern_regex_case_insensitive")
# Nota: (?:^|[^a-z0-9]) e (?:[^a-z0-9]|$) evitano falsi positivi dentro altre parole
# pur riconoscendo separatori come '_' e '-'
REGOLE_SEMANTICHE = [
    # 1. Amministrazione, Contabilità, Pagamenti e Assicurazioni
    (
        "_Amministrazione_Fatture",
        r"(?:^|[^a-z0-9])(fattur[ae]|invoice|ricevut[ae]|nota[_\s-]?credito|f24|quietanz[ae]|bonific[oi]|estratto[_\s-]?conto|iban|nexi|nobis|polizz[ae]|assicurazion[ei]|proforma)(?:[^a-z0-9]|$)"
    ),
    # 2. Lavoro Charter - Documenti di Viaggio & Imbarco
    (
        str(Path("_Lavoro_Charter") / "Documenti_Viaggio"),
        r"(?:^|[^a-z0-9])(ddv|documenti[_\s-]?viaggio|voucher|boarding|lista[_\s-]?imbarco|crew[_\s-]?list|contratto[_\s-]?noleggio)(?:[^a-z0-9]|$)"
    ),
    # 3. Lavoro Charter - Conferme Prenotazione & Preventivi
    (
        str(Path("_Lavoro_Charter") / "Prenotazioni_Preventivi"),
        r"(?:^|[^a-z0-9])(conferma[_\s-]?di[_\s-]?prenotazione|conferma[_\s-]?prenotazione|booking|preventiv[oi]|opzione)(?:[^a-z0-9]|$)"
    ),
    # 4. Lavoro Charter - Flotta, Cantieri, Listini & Partner
    (
        str(Path("_Lavoro_Charter") / "Flotta_Listini_Materiali"),
        r"(?:^|[^a-z0-9])(lagoon|bali|bavaria|dufour|jeanneau|beneteau|oceanis|sun[_\s-]?odyssey|excess|aquila|highfield|fountaine[_\s-]?pajot|listin[oi]|pricelist|scheda[_\s-]?tecnica|flotta|charter|yacht|nausys|mmk|portolano|snim|salone[_\s-]?nautico)(?:[^a-z0-9]|$)"
    ),
    # 5. Progetti Creativi - Editoria & Romanzo
    (
        str(Path("_Progetti_Creativi") / "Editoria_Romanzo"),
        r"(?:^|[^a-z0-9])(est[_\s-]?tenebris|tenebris|archivium|manoscritto|sinossi|impaginato|intrecci[_\s-]?edizioni)(?:[^a-z0-9]|$)"
    ),
    # 6. Progetti Creativi - Giochi di Ruolo & Boardgame
    (
        str(Path("_Progetti_Creativi") / "Giochi_GDR"),
        r"(?:^|[^a-z0-9])(gilda|scheda[_\s-]?personaggio|regolamento|dnd|d&d)(?:[^a-z0-9]|$)"
    ),
    # 7. Scuola, Università & Famiglia
    (
        "_Scuola_Famiglia",
        r"(?:^|[^a-z0-9])(marzolla|giorgi|durano|unile|salento|pagella|circolare|consiglio[_\s-]?di[_\s-]?istituto)(?:[^a-z0-9]|$)"
    ),
    # 8. Documenti Personali & Identità
    (
        "_Documenti_Personali",
        r"(?:^|[^a-z0-9])(carta[_\s-]?identita|passaporto|codice[_\s-]?fiscale|tessera[_\s-]?sanitaria|patente)(?:[^a-z0-9]|$)"
    ),
    # 9. Foto Smartphone & WhatsApp (cattura prefissi standard tipo IMG_2022..., VID_..., WA00...)
    (
        str(Path("_Immagini") / "Foto_Smartphone_WA"),
        r"^(?:img|vid|pxl|screenshot)[_\s-]?\d{4}|(?:^|[^a-z0-9])wa\d{4,}(?:[^a-z0-9]|$)"
    ),
]

# Compilazione preventiva delle regex per massime prestazioni
REGOLE_COMPILATE = [
    (cartella, re.compile(pattern, re.IGNORECASE))
    for cartella, pattern in REGOLE_SEMANTICHE
]

# === FALLBACK PER ESTENSIONE ===
CATEGORIE = {
    "_Immagini": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp", ".ico", ".heic", ".jfif", ".tiff", ".tif"},
    "_PDF": {".pdf"},
    "_Word_Testi": {".doc", ".docx", ".dot", ".dotx", ".txt", ".rtf", ".odt", ".epub", ".kpf", ".md", ".pages"},
    "_Excel_Dati": {".xls", ".xlsx", ".xlsm", ".xltx", ".csv", ".ods", ".numbers"},
    "_Email_Messaggi": {".eml", ".msg"},
    "_Archivi": {".zip", ".rar", ".7z", ".tar", ".gz"},
    "_Sviluppo_Web": {".html", ".htm", ".css", ".js", ".ts", ".jsx", ".tsx", ".json", ".ndjson", ".xml", ".php", ".py", ".sql", ".der", ".pem", ".keystore", ".sh", ".bat", ".inc", ".po", ".mo"},
    "_Video_Audio": {".mp4", ".mkv", ".avi", ".mov", ".mp3", ".wav", ".flac", ".ogg", ".m4a"},
    "_Installazioni": {".exe", ".msi", ".msix", ".apk", ".iso"},
    "_Grafica_Progetti": {".ai", ".psd", ".indd", ".idml", ".eps", ".fig", ".sketch"},
    "_Temporanei_Da_Eliminare": {".tmp", ".crdownload", ".part", ".log", ".bak"}
}

# Pattern per individuare suffissi di download/copia a fine nome (es. " (1)", " - Copia", "_copy2")
PATTERN_COPIA = re.compile(
    r'(?:\s*\(\d+\)|\s*-\s*copia(?:\s*\(\d+\))?|\s*-\s*copy(?:\s*\(\d+\))?|_copia\d*|_copy\d*)+$',
    re.IGNORECASE
)

def normalizza_nome(filepath: Path) -> str:
    """Restituisce il nome file normalizzato (minuscolo e senza suffissi di copia tipo '(1)')."""
    stem_pulito = PATTERN_COPIA.sub("", filepath.stem).strip()
    return f"{stem_pulito}{filepath.suffix}".lower()

def ha_suffisso_copia(filepath: Path) -> bool:
    """Verifica se il file ha un suffisso tipico da download duplicato o copia."""
    return bool(PATTERN_COPIA.search(filepath.stem))

def to_win_long_path(path: Path) -> str:
    """Aggiunge il prefisso \\\\?\\ su Windows per superare il limite dei 260 caratteri."""
    path_str = str(path.resolve())
    if os.name == "nt" and not path_str.startswith("\\\\?\\"):
        if path_str.startswith("\\\\"):
            return "\\\\?\\UNC\\" + path_str[2:]
        return "\\\\?\\" + path_str
    return path_str

def calcola_sha256(filepath: Path) -> str:
    """Calcola l'hash SHA-256 leggendo in modalità binaria."""
    hasher = hashlib.sha256()
    long_path = to_win_long_path(filepath)
    with open(long_path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()

def get_categoria(ext: str, filename: str) -> str:
    """Determina la cartella di destinazione per scarti, regole semantiche o estensione."""
    ext_lower = ext.lower()
    
    # 0. Priorità assoluta agli scarti e file temporanei
    if (
        filename == "access_log"
        or filename.startswith(".~lock.")
        or filename.startswith("~$")
        or ext_lower in CATEGORIE["_Temporanei_Da_Eliminare"]
    ):
        return "_Temporanei_Da_Eliminare"

    # 1. Controllo regole semantiche sul nome del file
    for cartella_dest, regex in REGOLE_COMPILATE:
        if regex.search(filename):
            return cartella_dest

    # 2. Fallback per estensione
    for cat, estensioni in CATEGORIE.items():
        if ext_lower in estensioni:
            return cat
            
    return "_Altro"

def mostra_progresso(corrente: int, totale: int, nome_file: str):
    """Stampa una barra di avanzamento percentuale su stderr (sempre visibile a video)."""
    if totale == 0:
        return
    percentuale = (corrente / totale) * 100
    lunghezza_barra = 25
    riempiti = int(lunghezza_barra * corrente // totale)
    barra = "█" * riempiti + "░" * (lunghezza_barra - riempiti)
    
    nome_breve = (nome_file[:32] + "...") if len(nome_file) > 35 else nome_file.ljust(35)
    sys.stderr.write(f"\r[{barra}] {percentuale:5.1f}% ({corrente}/{totale}) | {nome_breve}")
    sys.stderr.flush()

def esegui_riordino():
    file_visti = {}
    destinazioni_simulate = set()
    file_saltati = []
    spostati = 0
    duplicati = 0

    log_handle = open(LOG_FILE, "w", encoding="utf-8", buffering=1) if SALVA_LOG else None

    def log_solo_file(messaggio: str):
        if log_handle:
            log_handle.write(messaggio + "\n")
            log_handle.flush()

    try:
        intestazione = f"=== AVVIO RIORDINO ({'ANTEPRIMA DRY-RUN' if DRY_RUN else 'ESECUZIONE REALE'}) ==="
        print(intestazione, file=sys.stderr, flush=True)
        log_solo_file(intestazione + "\n")

        escludi = {"desktop.ini", LOG_FILE.name, Path(__file__).name}
        
        files_con_mtime = []
        for f in DOWNLOADS_DIR.iterdir():
            if f.name in escludi:
                continue
            try:
                if f.is_file():
                    mtime = os.stat(to_win_long_path(f)).st_mtime
                    files_con_mtime.append((f, mtime))
            except OSError as e:
                file_saltati.append((f.name, f"Errore lettura metadati: {e}"))
                log_solo_file(f"[ERRORE LETTURA] {f.name}: {e}")

        files_con_mtime.sort(key=lambda x: (ha_suffisso_copia(x[0]), len(x[0].name), x[1]))
        totale_files = len(files_con_mtime)

        if totale_files == 0:
            print("Nessun file da elaborare nella cartella Downloads.", file=sys.stderr, flush=True)
            return

        print(f"Trovati {totale_files} file da analizzare...\n", file=sys.stderr, flush=True)

        for indice, (file_path, mtime) in enumerate(files_con_mtime, start=1):
            mostra_progresso(indice, totale_files, file_path.name)

            try:
                # 1. Calcolo Hash SHA-256 e normalizzazione nome
                file_hash = calcola_sha256(file_path)
                nome_norm = normalizza_nome(file_path)
                chiave_univoca = (file_hash, nome_norm)

                # 2. Determinazione destinazione
                anno = str(datetime.fromtimestamp(mtime).year)
                categoria = get_categoria(file_path.suffix, file_path.name)

                if chiave_univoca in file_visti:
                    dest_dir = DOWNLOADS_DIR / categoria / anno / "_duplicati"
                    originale = file_visti[chiave_univoca]
                    tag = f"[DUPLICATO DI: {originale}]"
                    duplicati += 1
                else:
                    file_visti[chiave_univoca] = file_path.name
                    dest_dir = DOWNLOADS_DIR / categoria / anno
                    tag = "[SPOSTA]"
                    spostati += 1

                dest_path = dest_dir / file_path.name

                # 3. Gestione collisioni nome
                stem = file_path.stem
                suffix = file_path.suffix
                counter = 1
                while dest_path.exists() or str(dest_path).lower() in destinazioni_simulate:
                    dest_path = dest_dir / f"{stem}_copia{counter}{suffix}"
                    counter += 1

                destinazioni_simulate.add(str(dest_path).lower())

                nota_rinomina = f" (rinominato in {dest_path.name})" if dest_path.name != file_path.name else ""
                log_solo_file(f"{tag} {file_path.name} -> {dest_dir.relative_to(DOWNLOADS_DIR)}{nota_rinomina}")

                # 4. Spostamento effettivo
                if not DRY_RUN:
                    os.makedirs(to_win_long_path(dest_dir), exist_ok=True)
                    shutil.move(to_win_long_path(file_path), to_win_long_path(dest_path))

            except (PermissionError, OSError) as e:
                file_saltati.append((file_path.name, str(e)))
                log_solo_file(f"[SALTATO - ERRORE/IN USO] {file_path.name}: {e}")
            except Exception as e:
                file_saltati.append((file_path.name, f"Errore imprevisto: {e}"))
                log_solo_file(f"[ERRORE IMPREVISTO] {file_path.name}: {e}")

        print("\n", file=sys.stderr, flush=True)

        riepilogo = [
            "=== RIEPILOGO ===",
            f"File organizzati: {spostati}",
            f"Duplicati reali isolati: {duplicati}",
            f"File saltati (bloccati o in errore): {len(file_saltati)}"
        ]

        if file_saltati:
            riepilogo.append("\nDettaglio file saltati:")
            for nome, err in file_saltati:
                riepilogo.append(f" - {nome} ({err})")

        testo_riepilogo = "\n".join(riepilogo)
        print(testo_riepilogo, file=sys.stderr, flush=True)
        log_solo_file("\n" + testo_riepilogo)

    except KeyboardInterrupt:
        msg_interruzione = "\n\n[INTERROTTO MANUALMENTE DALL'UTENTE]"
        print(msg_interruzione, file=sys.stderr, flush=True)
        log_solo_file(msg_interruzione)
    finally:
        if log_handle:
            log_handle.close()
            print(f"\nLog salvato in sicurezza in: {LOG_FILE}", file=sys.stderr, flush=True)

if __name__ == "__main__":
    esegui_riordino()