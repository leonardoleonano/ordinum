import os
import re
import sys
import shutil
from datetime import datetime
from pathlib import Path
from collections import Counter

# ==============================================================================
# CONFIGURAZIONE
# ==============================================================================
DOWNLOAD_PATH = Path(r"C:/Users/leona/Documents")
DRY_RUN = True  # <-- IMPOSTA A False QUANDO SEI PRONTO PER SPOSTARE DAVVERO
LOG_FILE = DOWNLOAD_PATH / "_log_spostamento_cartelle_v2.txt"

# Parole chiave per categoria (in minuscolo).
# Le parole brevi (<= 4 caratteri) verranno cercate come PAROLA INTERA (\b...\b)
REGOLE = {
    "_Lavoro_Charter": [
        "charter", "yacht", "barca", "barche", "catamarano", "catamaran", "cata ", "cata-",
        "caicco", "gulet", "goletta", "skipper", "portolano", "lrdp", "rdp",
        "mmk", "nausys", "booking", "imbarco", "sbarco", "crociera", "flotilla",
        "aquila", "highfield", "snim", "salone nautico", "passenger", "preference",
        "boarding", "baseguide", "specsheet", "clientoffer", "offer_", "confirmation_",
        "nobis", "assicurati", "polizze", "polizza", "veliero", "cabin", "marina", "ormeggio",
        "destinazioni", "mappe basi", "pagine hub", "bali 41", "bali54", "gelidonya",
        "kaptan", "kugu", "sadri usta", "selim kaptan", "sumru", "susesi", "kaya guneri",
        "syrolana", "alisa", "antonela", "fantazija", "musandira", "sanda", "medcat",
        "ferretti", "oasis 2", "eolie", "egadi", "grecia", "greece", "croazia", "turchia",
        "turkey", "sardegna", "sicilia", "polinesia", "seychelles", "thailandia", "thailand",
        "thai", "bahamas", "bvi", "corsica", "gokova", "dode", "antalya", "atene", "intra",
        "contactyachts", "barbaros", "flyer agenzie", "ttg"
    ],
    "_Amministrazione_Fatture": [
        "fattur", "invoice", "ricevut", "bonifico", "pagamento", "nexi", "f24",
        "tasse", "agenzia delle entrate", "inps", "camera di commercio", "visura",
        "bilancio", "contabil", "estratto conto", "iban", "preventivo", "proforma",
        "bolletta", "utenze", "enel", "eni", "iretegas", "acqua", "tari", "imu",
        "730", "isee", "busta paga", "cud", "cu_", "stipendio", "partita iva", "p.iva",
        "commercialista", "rimborso", "quietanze", "netferry estratti"
    ],
    "_Scuola_Famiglia": [
        "scuola", "school", "schools", "liceo", "marzolla", "giorgi", "durano",
        "universit", "unisalento", "consiglio di istituto", "cdi", "verbale",
        "convocazione", "pagella", "autorizzazione", "gita", "maturit", "fsl", "pcto",
        "sofia", "davide", "classe", "registro", "docenti", "studenti", "libri di testo",
        "tasse scolastiche", "a2-key", "handbook", "sample-tests"
    ],
    os.path.join("_Progetti_Creativi", "Editoria_Romanzo"): [
        "tenebris", "archivium", "intrecci", "romanzo", "capitolo", "manoscritto",
        "editing", "quarta di copertina", "libro poesie", "libro-poesia", "poesie finale",
        "paperback", "epub", "kindle"
    ],
    os.path.join("_Progetti_Creativi", "Giochi_GDR"): [
        "gilda", "dnd", "d&d", "dungeons", "glork", "scheda personaggio", "mappa castello",
        "one-shot", "regolamento gdr", "carte trappola", "carte trappole", "carte tesoro", "master"
    ],
    os.path.join("_Progetti_Creativi", "Musica_Audio"): [
        "basso", "bass", "scaletta", "setlist", "siae", "borderline", "traccia",
        "beat", "rap", "stoner", "funk", "mix", "mastering", "spartito", "accordi"
    ],
    "_Sviluppo_Web": [
        "moviepicker", "movipicker", "foldo", "leonanolabs", "strapi", "vercel",
        "supabase", "github", "docker", "react", "next", "vue", "typescript", "sql",
        "postgres", "api", "xml", "json", "widget", "plugin", "package.json",
        "remotion", "favicon", "iconkitchen", "ic_launcher", "adaptive_icons",
        "appicons", "php", "php-bin", "owlcarousel", "cf7-to-api", "contact-form-to-any-api",
        "ardeek", "ardk", "template_files", "website template"
    ],
    "_Documenti_Personali": [
        "carta identit", "carta d'identit", "c.i.", "cie", "cni", "passaporto", "passport",
        "patente", "codice fiscale", "tessera sanitaria", "anagrafe", "residenza",
        "stato di famiglia", "referto", "medico", "analisi", "vaccino",
        "dacia", "sandero", "assicurazione auto", "bollo", "revisione", "garage"
    ],
    "_Viaggi": [
        "volo", "flight", "ryanair", "easyjet", "ita airways", "hotel", "airbnb",
        "itinerario", "stoccolma", "stockholm", "londra", "london", "monaco", "munich",
        "uppsala", "vaxholm", "holafly", "esim", "boarding pass"
    ],
    "_Archivi_Installazioni": [
        "portable", "platform-tools", "usb_driver", "jadx", "genp", "antispy",
        "hddscan", "health-check", "wiztree", "installer", "setup"
    ]
}

# Estensioni per fallback se non ci sono parole chiave
EXT_MAP = {
    ".pdf": "_PDF",
    ".doc": "_Word_Testi", ".docx": "_Word_Testi", ".odt": "_Word_Testi", ".txt": "_Word_Testi", ".rtf": "_Word_Testi",
    ".xls": "_Excel_Dati", ".xlsx": "_Excel_Dati", ".csv": "_Excel_Dati", ".ods": "_Excel_Dati",
    ".jpg": "_Immagini", ".jpeg": "_Immagini", ".png": "_Immagini", ".webp": "_Immagini", ".gif": "_Immagini", ".svg": "_Immagini", ".heic": "_Immagini", ".ico": "_Immagini",
    ".mp4": "_Video_Audio", ".mov": "_Video_Audio", ".avi": "_Video_Audio", ".mkv": "_Video_Audio", ".mp3": "_Video_Audio", ".wav": "_Video_Audio",
    ".zip": "_Archivi_Installazioni", ".rar": "_Archivi_Installazioni", ".7z": "_Archivi_Installazioni", ".exe": "_Archivi_Installazioni", ".msi": "_Archivi_Installazioni", ".tar": "_Archivi_Installazioni",
    ".ttf": "_Immagini", ".otf": "_Immagini", ".woff": "_Immagini", ".woff2": "_Immagini", ".eps": "_Immagini", ".ai": "_Immagini"
}

def match_keyword(kw: str, text: str) -> bool:
    """Usa parola intera per keyword brevi (<=4 caratteri) per evitare falsi positivi."""
    if len(kw.strip()) <= 4 and kw.isalnum():
        return bool(re.search(rf"\b{re.escape(kw)}\b", text))
    return kw in text

def aggiorna_barra(corrente: int, totale: int, testo_riga: str):
    """Stampa una barra di caricamento e il singolo rigo aggiornato sul posto."""
    larghezza_barra = 30
    percentuale = (corrente / totale) * 100
    riempimento = int(larghezza_barra * corrente // totale)
    barra = "█" * riempimento + "-" * (larghezza_barra - riempimento)

    # Tronca il testo del singolo rigo in base alla larghezza del terminale per evitare a capo
    term_width = shutil.get_terminal_size((110, 20)).columns
    prefisso = f"\r[{barra}] {percentuale:5.1f}% ({corrente}/{totale}) | "
    spazio_rimanente = max(15, term_width - len(prefisso) - 1)

    if len(testo_riga) > spazio_rimanente:
        testo_visibile = testo_riga[:spazio_rimanente - 3] + "..."
    else:
        testo_visibile = testo_riga.ljust(spazio_rimanente)

    sys.stdout.write(prefisso + testo_visibile)
    sys.stdout.flush()

def organizza_cartelle():
    if not DOWNLOAD_PATH.exists():
        print(f"Errore: La cartella {DOWNLOAD_PATH} non esiste.")
        return

    cartelle = sorted(
        [d for d in DOWNLOAD_PATH.iterdir() if d.is_dir() and not d.name.startswith("_")],
        key=lambda x: x.name.lower()
    )
    totale = len(cartelle)

    if totale == 0:
        print(f"Nessuna sottocartella da organizzare trovata in {DOWNLOAD_PATH}.")
        return

    print(f"Avvio elaborazione di {totale} cartelle (DRY_RUN = {DRY_RUN})...\n")

    log_lines = [
        f"=== REPORT ANALISI CARTELLE V2 ({datetime.now().strftime('%Y-%m-%d %H:%M:%S')}) | DRY-RUN: {DRY_RUN} ===",
        ""
    ]

    spostate = 0

    for idx, cartella in enumerate(cartelle, start=1):
        # Mostra immediatamente quale cartella sta analizzando
        aggiorna_barra(idx - 1, totale, f"Analisi: {cartella.name}...")

        punteggi = {cat: 0 for cat in REGOLE}
        nome_cartella_lower = cartella.name.lower()

        # 1. Analisi nome cartella (+6 punti per parola chiave)
        for cat, keywords in REGOLE.items():
            for kw in keywords:
                if match_keyword(kw, nome_cartella_lower):
                    punteggi[cat] += 6

        # 2. Analisi ricorsiva dei file interni (+1 punto per parola chiave)
        files_interni = []
        ext_counter = Counter()

        for root, _, files in os.walk(cartella):
            for f in files:
                file_path = Path(root) / f
                files_interni.append(file_path)
                file_lower = f.lower()
                ext = file_path.suffix.lower()

                if ext:
                    ext_counter[ext] += 1

                for cat, keywords in REGOLE.items():
                    for kw in keywords:
                        if match_keyword(kw, file_lower):
                            punteggi[cat] += 1

        # Trova categoria tematica migliore
        best_cat = max(punteggi, key=punteggi.get)
        max_score = punteggi[best_cat]

        # 3. Fallback se nessuna parola chiave corrisponde
        if max_score == 0:
            if not files_interni:
                best_cat = os.path.join("_Altro", "Cartelle_Vuote")
                motivo = "Cartella vuota"
            else:
                top_ext, _ = ext_counter.most_common(1)[0] if ext_counter else ("", 0)
                if top_ext in EXT_MAP:
                    best_cat = EXT_MAP[top_ext]
                    motivo = f"Prevalenza file {top_ext} ({len(files_interni)} file)"
                else:
                    best_cat = "_Altro"
                    motivo = f"Tipologia mista/sconosciuta ({len(files_interni)} file)"
        else:
            motivo = f"Match parole chiave (punteggio: {max_score}, {len(files_interni)} file)"

        # 4. Determina l'anno (dal nome cartella, altrimenti ultima modifica più recente tra i file)
        match_anno = re.search(r"(20[1-2][0-9])", cartella.name)
        if match_anno:
            anno = match_anno.group(1)
        elif files_interni:
            latest_mtime = max(f.stat().st_mtime for f in files_interni)
            anno = str(datetime.fromtimestamp(latest_mtime).year)
        else:
            anno = str(datetime.fromtimestamp(cartella.stat().st_mtime).year)

        dest_dir_parent = DOWNLOAD_PATH / best_cat / anno
        dest_path = dest_dir_parent / cartella.name

        # Gestione collisioni
        if dest_path.exists():
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            dest_path = dest_dir_parent / f"{cartella.name}_{timestamp}"

        riga_log = f"[SPOSTA] '{cartella.name}'  --->  '{best_cat}\\{anno}\\{cartella.name}'  | Motivo: {motivo}"
        log_lines.append(riga_log)

        if not DRY_RUN:
            dest_dir_parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(cartella), str(dest_path))

        spostate += 1
        aggiorna_barra(idx, totale, f"{cartella.name} -> {best_cat}\\{anno}")

    print()  # Va a capo al termine della barra
    log_lines.extend(["", f"Totale cartelle elaborate: {spostate}"])
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(log_lines))

    print(f"\nCompletato! Elaborate {spostate} cartelle.")
    print(f"Log salvato in: {LOG_FILE}")
    if DRY_RUN:
        print("ATTENZIONE: Modalità DRY-RUN attiva. Nessuna cartella è stata spostata.")
        print("Controlla il log e imposta DRY_RUN = False nello script per eseguire.")

if __name__ == "__main__":
    organizza_cartelle()