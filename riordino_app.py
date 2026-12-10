# -*- coding: utf-8 -*-
"""
ORDINUM - Smart File Organizer
App standalone Windows per organizzare file e sottocartelle di una cartella madre.
Build exe: vedi build_exe.bat (PySide6)
"""
import os
import re
import sys
import shutil
import hashlib
import threading
import queue
from datetime import datetime
from pathlib import Path
from collections import Counter

APP_NAME = "ORDINUM"
APP_SUBTITLE = "Smart File Organizer"
APP_VERSION = "1.2"

# Palette
NAVY = "#17283E"
NAVY_LIGHT = "#1F3550"
NAVY_ACTIVE = "#24466B"
AZURE = "#61B2FF"
BLUE = "#2F80ED"
GREEN = "#2FA866"
PURPLE = "#6D5BD0"
BG = "#F4F7FB"
CARD = "#FFFFFF"
BORDER = "#DCE3EC"
TEXT = "#22303F"
MUTED = "#6B7787"
RED = "#C0392B"
AMBER = "#B8860B"

FONT = ("Segoe UI", 9)
FONT_B = ("Segoe UI", 9, "bold")
FONT_H = ("Segoe UI Semibold", 15)
FONT_MONO = ("Consolas", 9)


def asset_path(name: str) -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))
    return base / "assets" / name


# ==============================================================================
# REGOLE PREDEFINITE (incorporate, stesso contenuto di regole.json)
# ==============================================================================
REGOLE_JSON = r'''{
  "sem_file": {
    "_Amministrazione_Fatture": "(?:^|[^a-z0-9])(fattur[ae]|invoice|ricevut[ae]|nota[\\s_-]?credito|f24|quietanz[ae]|bonific[oi]|estratto[\\s_-]?conto|iban|bollett[ae]|utenze|mav|rav|pago[\\s_-]?pa|preventiv[oi]|proforma|ordine|ordinativo|ddt|bolla[\\s_-]?accompagnamento|busta[\\s_-]?paga|cedolino|cud|cu[\\s_-]?\\d{4}|730|isee|visura|bilancio|contabilit[aà]|modello[\\s_-]?unico)(?:[^a-z0-9]|$)",
    "_Contratti_Legale": "(?:^|[^a-z0-9])(contratt[oi]|accord[oi]|scrittura[\\s_-]?privata|delega|procura|atto|verbale|privacy|gdpr|informativa|terms|condizioni[\\s_-]?generali|nda|statuto|regolamento|polizz[ae]|assicurazion[ei]|sinistro)(?:[^a-z0-9]|$)",
    "_Documenti_Personali": "(?:^|[^a-z0-9])(carta[\\s_-]?d?[\\s_-]?identit[aà]|cie|cni|passaport[oi]|passport|codice[\\s_-]?fiscale|tessera[\\s_-]?sanitaria|patente|certificat[oi]|anagrafe|residenza|stato[\\s_-]?di[\\s_-]?famiglia|nascita|matrimonio|curriculum|cv|lettera[\\s_-]?presentazione|cover[\\s_-]?letter|refert[oi]|analisi|esam[ei]|ricetta|prescrizione|vaccin[oi]|green[\\s_-]?pass|libretto|bollo|revisione)(?:[^a-z0-9]|$)",
    "_Lavoro_Progetti": "(?:^|[^a-z0-9])(presentazione|pitch|brief|proposta|report|relazione|analisi|progetto|project|specifiche|roadmap|deliverable|meeting|riunione|minuta|appunti|catalogo|listin[oi]|pricelist|brochure|flyer|locandina|comunicato|rassegna[\\s_-]?stampa|logo|brand)(?:[^a-z0-9]|$)",
    "_Studio_Formazione": "(?:^|[^a-z0-9])(dispens[ae]|lezion[ei]|corso|corsi|esam[ei]|tesi|tesina|riassunt[oi]|schemi|eserciz[io]|soluzion[ei]|programma|syllabus|manuale|guida|tutorial|ebook|pagella|circolare|scuola|universit[aà]|attestato|diploma|laurea|master)(?:[^a-z0-9]|$)",
    "_Viaggi_Prenotazioni": "(?:^|[^a-z0-9])(bigliett[oi]|ticket|volo|voli|flight|boarding[\\s_-]?pass|carta[\\s_-]?imbarco|prenotazion[ei]|booking|voucher|hotel|b&b|airbnb|itinerario|check[\\s_-]?in|check[\\s_-]?out|treno|trenitalia|italo|ryanair|easyjet|ita[\\s_-]?airways|lufthansa|noleggio|rent[\\s_-]?a[\\s_-]?car)(?:[^a-z0-9]|$)",
    "_Immagini/Screenshot_Smartphone": "^(?:img|vid|pxl|screenshot|screen|photo|dsc|dcim)[\\s_-]?\\d{4}|(?:^|[^a-z0-9])(?:wa\\d{4,}|schermata|whatsapp[\\s_-]?image|whatsapp[\\s_-]?video)(?:[^a-z0-9]|$)"
  },
  "estensioni": {
    "_Immagini": [".bmp", ".gif", ".heic", ".heif", ".ico", ".jfif", ".jpeg", ".jpg", ".png", ".raw", ".svg", ".tif", ".tiff", ".webp"],
    "_PDF": [".pdf"],
    "_Word_Testi": [".doc", ".docx", ".dot", ".dotx", ".epub", ".kpf", ".md", ".mobi", ".odt", ".pages", ".rtf", ".txt"],
    "_Excel_Dati": [".csv", ".numbers", ".ods", ".tsv", ".xls", ".xlsm", ".xlsx", ".xltx"],
    "_Presentazioni": [".key", ".odp", ".pps", ".ppsx", ".ppt", ".pptx"],
    "_Email_Messaggi": [".eml", ".mbox", ".msg"],
    "_Archivi": [".7z", ".bz2", ".gz", ".rar", ".tar", ".tgz", ".xz", ".zip"],
    "_Sviluppo_Codice": [".bat", ".c", ".cpp", ".cs", ".css", ".env", ".go", ".htm", ".html", ".java", ".js", ".json", ".jsx", ".kt", ".lua", ".php", ".ps1", ".py", ".rb", ".rs", ".sh", ".sql", ".swift", ".ts", ".tsx", ".vue", ".xml", ".yaml", ".yml"],
    "_Video_Audio": [".aac", ".avi", ".flac", ".m4a", ".m4v", ".mkv", ".mov", ".mp3", ".mp4", ".ogg", ".opus", ".wav", ".webm", ".wmv"],
    "_Installazioni_Software": [".apk", ".appimage", ".deb", ".dmg", ".exe", ".ipa", ".iso", ".msi", ".msix", ".pkg", ".rpm"],
    "_Grafica_Design": [".afdesign", ".afphoto", ".ai", ".cdr", ".eps", ".fig", ".idml", ".indd", ".psd", ".sketch", ".xd"],
    "_Font_Caratteri": [".eot", ".otf", ".ttf", ".woff", ".woff2"],
    "_3D_CAD": [".3ds", ".blend", ".dwg", ".dxf", ".fbx", ".glb", ".gltf", ".obj", ".step", ".stl"],
    "_Temporanei_Da_Eliminare": [".bak", ".crdownload", ".download", ".log", ".old", ".part", ".swp", ".tmp"]
  },
  "cartelle": {
    "_Amministrazione_Fatture": [
      "fattur", "invoice", "ricevut", "bonifico", "pagamento", "f24", "tasse",
      "agenzia delle entrate", "inps", "camera di commercio", "visura", "bilancio",
      "contabil", "estratto conto", "iban", "preventivo", "proforma", "bolletta",
      "utenze", "730", "isee", "busta paga", "cedolino", "cud", "stipendio",
      "partita iva", "commercialista", "rimborso", "quietanz", "ddt"
    ],
    "_Contratti_Legale": [
      "contratt", "legale", "avvocato", "notaio", "privacy", "gdpr", "delega",
      "procura", "verbale", "statuto", "regolamento", "polizza", "assicurazion", "sinistro"
    ],
    "_Documenti_Personali": [
      "carta identit", "carta d'identit", "cie", "cni", "passaporto", "passport",
      "patente", "codice fiscale", "tessera sanitaria", "anagrafe", "residenza",
      "stato di famiglia", "referto", "medico", "analisi", "vaccino", "ricetta",
      "curriculum", "cv", "auto", "bollo", "revisione", "libretto"
    ],
    "_Lavoro_Progetti": [
      "lavoro", "progett", "project", "cliente", "clienti", "catalogo", "listin",
      "brochure", "marketing", "comunicazione", "brand", "logo", "presentazione",
      "report", "riunione", "meeting", "fornitori", "ufficio", "azienda"
    ],
    "_Studio_Formazione": [
      "scuola", "school", "liceo", "istituto", "universit", "corso", "corsi",
      "lezion", "dispens", "esame", "esami", "tesi", "appunti", "manuale",
      "pagella", "circolare", "formazione", "attestato", "diploma", "laurea", "studente"
    ],
    "_Viaggi_Prenotazioni": [
      "viaggio", "viaggi", "vacanza", "vacanze", "volo", "flight", "ryanair",
      "easyjet", "ita airways", "lufthansa", "trenitalia", "italo", "hotel",
      "airbnb", "booking", "prenotazione", "itinerario", "boarding pass", "biglietti"
    ],
    "_Sviluppo_Codice": [
      "src", "dist", "build", "node_modules", "github", "gitlab", "docker",
      "vercel", "supabase", "firebase", "aws", "react", "next", "vue", "angular",
      "python", "django", "flask", "laravel", "wordpress", "plugin", "widget",
      "api", "sql", "postgres", "mysql", "mongodb", "json", "xml", "typescript",
      "javascript", "frontend", "backend", "database", "repo", "website", "template"
    ],
    "_Grafica_Design": [
      "grafica", "design", "mockup", "icon", "icons", "favicon", "vettoriale",
      "vector", "illustrator", "photoshop", "figma", "canva", "font", "fonts",
      "texture", "pattern", "banner", "social", "instagram", "carosello"
    ],
    "_Foto_Video": [
      "foto", "photos", "pics", "immagini", "images", "galleria", "gallery",
      "album", "camera", "dcim", "screenshot", "screenshots", "whatsapp",
      "video", "videos", "filmati", "registrazioni", "audio", "musica", "podcast"
    ],
    "_Archivi_Installazioni": [
      "setup", "installer", "portable", "driver", "drivers", "software",
      "programmi", "utility", "tools", "backup", "archivio", "iso"
    ]
  },
  "ext_map_cartelle": {
    ".pdf": "_PDF",
    ".doc": "_Word_Testi",
    ".docx": "_Word_Testi",
    ".odt": "_Word_Testi",
    ".txt": "_Word_Testi",
    ".rtf": "_Word_Testi",
    ".md": "_Word_Testi",
    ".epub": "_Word_Testi",
    ".xls": "_Excel_Dati",
    ".xlsx": "_Excel_Dati",
    ".csv": "_Excel_Dati",
    ".ods": "_Excel_Dati",
    ".ppt": "_Presentazioni",
    ".pptx": "_Presentazioni",
    ".odp": "_Presentazioni",
    ".key": "_Presentazioni",
    ".jpg": "_Immagini",
    ".jpeg": "_Immagini",
    ".png": "_Immagini",
    ".webp": "_Immagini",
    ".gif": "_Immagini",
    ".svg": "_Immagini",
    ".heic": "_Immagini",
    ".ico": "_Immagini",
    ".mp4": "_Video_Audio",
    ".mov": "_Video_Audio",
    ".avi": "_Video_Audio",
    ".mkv": "_Video_Audio",
    ".mp3": "_Video_Audio",
    ".wav": "_Video_Audio",
    ".flac": "_Video_Audio",
    ".zip": "_Archivi_Installazioni",
    ".rar": "_Archivi_Installazioni",
    ".7z": "_Archivi_Installazioni",
    ".exe": "_Archivi_Installazioni",
    ".msi": "_Archivi_Installazioni",
    ".dmg": "_Archivi_Installazioni",
    ".iso": "_Archivi_Installazioni",
    ".tar": "_Archivi_Installazioni",
    ".ai": "_Grafica_Design",
    ".eps": "_Grafica_Design",
    ".psd": "_Grafica_Design",
    ".fig": "_Grafica_Design",
    ".indd": "_Grafica_Design",
    ".ttf": "_Grafica_Design",
    ".otf": "_Grafica_Design",
    ".woff": "_Grafica_Design",
    ".woff2": "_Grafica_Design",
    ".py": "_Sviluppo_Codice",
    ".js": "_Sviluppo_Codice",
    ".ts": "_Sviluppo_Codice",
    ".html": "_Sviluppo_Codice",
    ".css": "_Sviluppo_Codice",
    ".php": "_Sviluppo_Codice",
    ".sql": "_Sviluppo_Codice",
    ".json": "_Sviluppo_Codice",
    ".xml": "_Sviluppo_Codice"
  },
  "raggruppamenti": {}
}
'''


PATTERN_COPIA = re.compile(
    r'(?:\s*\(\d+\)|\s*-\s*copia(?:\s*\(\d+\))?|\s*-\s*copy(?:\s*\(\d+\))?|_copia\d*|_copy\d*)+$',
    re.IGNORECASE
)

ESCLUDI_SEMPRE = {"desktop.ini", "thumbs.db"}


def rules_file_path() -> Path:
    """regole.json accanto all'exe (o allo script)."""
    base = Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).parent
    return base / "regole.json"


def carica_testo_aiuto() -> str:
    """Testo della pagina Aiuto: solo la versione incorporata negli assets
    (assets/aiuto.html serve in fase di compilazione, non va distribuito)."""
    p = asset_path("aiuto.html")
    if p.exists():
        try:
            return p.read_text(encoding="utf-8")
        except OSError:
            pass
    return "<b>Aiuto</b><br>File aiuto.html non trovato."


def default_rules():
    """Regole di fabbrica incorporate nell'eseguibile."""
    import json
    return json.loads(REGOLE_JSON)


def carica_regole(path: Path) -> dict:
    """Carica regole da JSON. Solleva ValueError se formato non valido."""
    import json
    data = json.loads(path.read_text(encoding="utf-8"))
    rules = default_rules()
    for key in rules:
        if key in data:
            if not isinstance(data[key], dict):
                raise ValueError(f"'{key}' deve essere un oggetto/dizionario")
            rules[key] = data[key]
    return rules


def salva_regole(rules: dict, path: Path):
    import json
    path.write_text(json.dumps(rules, ensure_ascii=False, indent=2), encoding="utf-8")


def compila_regole(rules: dict) -> dict:
    """Prepara le strutture usate dall'engine (regex compilate, mappe)."""
    tmp = {c: set(exts) for c, exts in rules["estensioni"].items()}
    return {
        "sem": {c: re.compile(p, re.IGNORECASE) for c, p in rules["sem_file"].items()},
        "categorie_ext": tmp,
        "ext_map": {e: c for c, exts in rules["estensioni"].items() for e in exts},
        "cartelle": rules["cartelle"],
        "ext_map_cartelle": rules["ext_map_cartelle"],
        "raggruppa": {c: re.compile(p, re.IGNORECASE)
                      for c, p in (rules.get("raggruppamenti") or {}).items()},
    }


def to_win_long_path(path) -> str:
    """Prefisso \\?\ su Windows per superare il limite dei 260 caratteri."""
    path_str = str(Path(path).resolve())
    if os.name == "nt" and not path_str.startswith("\\\\?\\"):
        if path_str.startswith("\\\\"):
            return "\\\\?\\UNC\\" + path_str[2:]
        return "\\\\?\\" + path_str
    return path_str


def calcola_sha256(filepath: Path) -> str:
    hasher = hashlib.sha256()
    with open(to_win_long_path(filepath), "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def normalizza_nome(filepath: Path) -> str:
    stem_pulito = PATTERN_COPIA.sub("", filepath.stem).strip()
    return f"{stem_pulito}{filepath.suffix}".lower()


def ha_suffisso_copia(filepath: Path) -> bool:
    return bool(PATTERN_COPIA.search(filepath.stem))


def match_keyword(kw: str, text: str) -> bool:
    if len(kw.strip()) <= 4 and kw.isalnum():
        return bool(re.search(rf"\b{re.escape(kw)}\b", text))
    return kw in text


# ==============================================================================
# SCANSIONE CONTENUTO (opzionale)
# ==============================================================================
EXT_SCANNABILI = {".pdf", ".docx", ".txt", ".csv", ".md", ".html", ".xml", ".json", ".eml"}
MAX_SCAN_BYTES = 20 * 1024 * 1024   # oltre 20 MB: salta la scansione contenuto
MAX_CHARS_TESTO = 10000             # caratteri massimi analizzati per i testi
MAX_PAGINE_PDF = 2                  # pagine massime estratte dai PDF


def estrai_testo_pdf(path: Path, max_pagine: int = MAX_PAGINE_PDF) -> str:
    """Prime pagine di un PDF. Errori (password, corrotto, scansione) -> stringa vuota."""
    try:
        PdfReader = None
        try:
            from pypdf import PdfReader  # type: ignore
        except ImportError:
            try:
                from PyPDF2 import PdfReader  # type: ignore  # vecchio nome pacchetto
            except ImportError:
                pass
        if PdfReader is not None:
            reader = PdfReader(to_win_long_path(path))
            out = []
            for page in reader.pages[:max_pagine]:
                out.append(page.extract_text() or "")
            return "\n".join(out)[:MAX_CHARS_TESTO]
        try:
            import fitz  # type: ignore  # PyMuPDF, se presente
        except ImportError:
            return ""
        with fitz.open(to_win_long_path(path)) as doc:
            return "\n".join(
                doc[i].get_text() for i in range(min(max_pagine, len(doc)))
            )[:MAX_CHARS_TESTO]
    except Exception:
        return ""


def estrai_testo_docx(path: Path) -> str:
    """Testo dei primi paragrafi di un .docx letto come zip (nessuna dipendenza)."""
    import zipfile
    try:
        with zipfile.ZipFile(to_win_long_path(path)) as z:
            xml = z.read("word/document.xml").decode("utf-8", errors="replace")
    except Exception:
        return ""
    # spaziatura al posto dei tag, poi compatta: sufficiente per la ricerca di keyword
    testo = re.sub(r"<[^>]+>", " ", xml)
    testo = re.sub(r"\s+", " ", testo)
    return testo[:MAX_CHARS_TESTO]


def estrai_testo_file(path: Path) -> str:
    """Estrae un campione di testo dal file in base all'estensione. Mai eccezioni."""
    ext = path.suffix.lower()
    if ext == ".pdf":
        return estrai_testo_pdf(path)
    if ext == ".docx":
        return estrai_testo_docx(path)
    try:
        with open(to_win_long_path(path), "rb") as f:
            raw = f.read(65536)
    except OSError:
        return ""
    return raw.decode("utf-8", errors="replace")[:MAX_CHARS_TESTO]


def sanitizza_gruppo(g: str) -> str:
    """Rende il valore catturato dal raggruppamento un nome di cartella sicuro."""
    g = re.sub(r'[\\/:*?"<>|]', "", (g or "").strip()).strip(" ._-")
    g = re.sub(r"\s+", "_", g)
    return g[:40]


def _applica_raggruppamento(cat: str, motivo: str, filename: str, rc):
    """Se la categoria ha una regola di raggruppamento e il nome file corrisponde,
    inserisce il valore catturato come sottocartella: cat/<valore> (l'anno resta dopo)."""
    ragg = rc.get("raggruppa", {}).get(cat)
    if not ragg:
        return cat, motivo
    m = ragg.search(filename)
    if not m:
        return cat, motivo
    g = sanitizza_gruppo(m.group(1) if m.groups() else m.group(0))
    if not g:
        return cat, motivo
    return str(Path(cat) / g), f"{motivo} — gruppo «{g}»"


def categoria_file(ext: str, filename: str, sem_attive, ext_attive, rc,
                   path=None, scan_content: bool = False):
    """Restituisce (categoria, motivo). rc = regole compilate.
    Cascata: regex sul nome -> (opz.) regex sul contenuto -> fallback estensione."""
    cat, motivo = _categoria_base(ext, filename, sem_attive, ext_attive, rc, path, scan_content)
    return _applica_raggruppamento(cat, motivo, filename, rc)


def _categoria_base(ext: str, filename: str, sem_attive, ext_attive, rc,
                    path=None, scan_content: bool = False):
    ext_lower = ext.lower()
    tmp_exts = rc["categorie_ext"].get("_Temporanei_Da_Eliminare", set())
    if (
        filename == "access_log"
        or filename.startswith(".~lock.")
        or filename.startswith("~$")
        or (ext_lower in tmp_exts and "_Temporanei_Da_Eliminare" in ext_attive)
    ):
        return "_Temporanei_Da_Eliminare", "File temporaneo/scarto"

    # 1. regex sul nome del file (priorita' massima)
    for cat, regex in rc["sem"].items():
        if cat in sem_attive and regex.search(filename):
            return cat, "Regola semantica sul nome"

    # 2. opzionale: regex sul contenuto (solo whitelist, entro il cap dimensionale)
    if scan_content and path is not None and ext_lower in EXT_SCANNABILI:
        try:
            if path.stat().st_size <= MAX_SCAN_BYTES:
                testo = estrai_testo_file(path)
                if testo:
                    for cat, regex in rc["sem"].items():
                        if cat in sem_attive and regex.search(testo):
                            return cat, "Regola semantica sul contenuto"
        except OSError:
            pass

    # 3. fallback per estensione
    cat = rc["ext_map"].get(ext_lower)
    if cat and cat in ext_attive:
        return cat, f"Estensione {ext_lower}"
    return "_Altro", "Nessuna regola corrispondente"


def analizza(root: Path, opts: dict, progress_cb, log_cb, stop_flag):
    """
    Analisi della cartella. Restituisce (operazioni, saltati).
    operazioni: lista di dict con chiavi:
      source(Path), dest(Path), categoria, azione ('move'|'dup'), motivo, ext, size, is_dir
    """
    rc = compila_regole(opts["rules"])
    ops = []
    saltati = []
    destinazioni_simulate = set()
    file_visti = {}

    entries = list(root.iterdir())
    targets = []
    for e in entries:
        if e.name in ESCLUDI_SEMPRE or e.name.lower() == Path(__file__).name.lower():
            continue
        try:
            if e.is_file() and opts["mode_files"]:
                targets.append(e)
            elif e.is_dir() and opts["mode_folders"] and not e.name.startswith("_") \
                    and not e.name.startswith(opts.get("prefix", "_") or "_"):
                targets.append(e)
        except OSError as ex:
            saltati.append((e.name, str(ex)))

    # Gli originali prima delle copie "(1)": cosi' e' la copia a finire in _duplicati
    targets.sort(key=lambda x: (
        x.is_file() and ha_suffisso_copia(x),
        len(x.name),
        x.stat().st_mtime if x.exists() else 0,
    ))

    totale = len(targets)
    log_cb(f"Trovati {totale} elementi da analizzare in {root}")

    for idx, item in enumerate(targets, start=1):
        if stop_flag.is_set():
            log_cb("Analisi interrotta dall'utente.")
            break
        progress_cb(idx - 1, totale, item.name)
        try:
            if item.is_file():
                ops.append(_piano_file(item, root, opts, rc, file_visti, destinazioni_simulate))
            else:
                ops.append(_piano_cartella(item, root, opts, rc, destinazioni_simulate))
        except OSError as ex:
            saltati.append((item.name, str(ex)))
            log_cb(f"[SALTATO] {item.name}: {ex}")
        except Exception as ex:
            saltati.append((item.name, f"Errore imprevisto: {ex}"))
            log_cb(f"[ERRORE] {item.name}: {ex}")
        progress_cb(idx, totale, item.name)

    return ops, saltati


def applica_prefisso(cat: str, prefix: str) -> str:
    """Sostituisce il prefisso '_' iniziale delle parti di categoria col prefisso scelto."""
    if not prefix or prefix == "_":
        return cat
    parts = [(prefix + p[1:]) if p.startswith("_") else p for p in Path(cat).parts]
    return str(Path(*parts))


def _destinazione_unica(dest_dir: Path, name: str, simulate: set):
    dest = dest_dir / name
    stem, suffix = dest.stem, dest.suffix
    n = 1
    while dest.exists() or str(dest).lower() in simulate:
        dest = dest_dir / f"{stem}_copia{n}{suffix}"
        n += 1
    simulate.add(str(dest).lower())
    return dest


def _piano_file(item: Path, root: Path, opts, rc, file_visti, simulate):
    ext = item.suffix
    cat, motivo = categoria_file(ext, item.name, opts["sem_attive"], opts["ext_attive"], rc,
                                 path=item, scan_content=opts.get("scan_content", False))
    anno = str(datetime.fromtimestamp(item.stat().st_mtime).year) if opts["use_year"] else ""

    azione = "move"
    if opts["detect_dup"]:
        h = calcola_sha256(item)
        chiave = (h, normalizza_nome(item))
        if chiave in file_visti:
            azione = "dup"
            motivo = f"Duplicato di '{file_visti[chiave]}'"
        else:
            file_visti[chiave] = item.name

    cat = applica_prefisso(cat, opts.get("prefix", "_"))
    dest_dir = root / cat / anno if anno else root / cat
    if azione == "dup":
        dest_dir = dest_dir / "_duplicati"
    dest = _destinazione_unica(dest_dir, item.name, simulate)
    return {
        "source": item, "dest": dest, "categoria": cat, "azione": azione,
        "motivo": motivo, "ext": ext.lower() or "-", "size": item.stat().st_size,
        "is_dir": False,
    }


def _piano_cartella(cartella: Path, root: Path, opts, rc, simulate):
    regole_attive = {c: kws for c, kws in rc["cartelle"].items() if c in opts["fld_attive"]}
    punteggi = {cat: 0 for cat in regole_attive}
    nome_lower = cartella.name.lower()

    for cat, keywords in regole_attive.items():
        for kw in keywords:
            if match_keyword(kw, nome_lower):
                punteggi[cat] += 6

    files_interni = []
    ext_counter = Counter()
    for r, _, files in os.walk(cartella):
        for f in files:
            fp = Path(r) / f
            files_interni.append(fp)
            if fp.suffix:
                ext_counter[fp.suffix.lower()] += 1
            fl = f.lower()
            for cat, keywords in regole_attive.items():
                for kw in keywords:
                    if match_keyword(kw, fl):
                        punteggi[cat] += 1

    if punteggi:
        best_cat = max(punteggi, key=punteggi.get)
        max_score = punteggi[best_cat]
    else:
        best_cat, max_score = "_Altro", 0

    if max_score == 0:
        if not files_interni:
            best_cat = str(Path("_Altro") / "Cartelle_Vuote")
            motivo = "Cartella vuota"
        else:
            top_ext = ext_counter.most_common(1)[0][0] if ext_counter else ""
            emc = rc["ext_map_cartelle"]
            if top_ext in emc and emc[top_ext] in opts["ext_attive"]:
                best_cat = emc[top_ext]
                motivo = f"Prevalenza file {top_ext} ({len(files_interni)} file)"
            else:
                best_cat = "_Altro"
                motivo = f"Tipologia mista/sconosciuta ({len(files_interni)} file)"
    else:
        motivo = f"Parole chiave (punteggio {max_score}, {len(files_interni)} file)"

    if opts["use_year"]:
        m = re.search(r"(20[1-2][0-9])", cartella.name)
        if m:
            anno = m.group(1)
        elif files_interni:
            anno = str(datetime.fromtimestamp(max(f.stat().st_mtime for f in files_interni)).year)
        else:
            anno = str(datetime.fromtimestamp(cartella.stat().st_mtime).year)
    else:
        anno = ""

    best_cat = applica_prefisso(best_cat, opts.get("prefix", "_"))
    dest_dir = root / best_cat / anno if anno else root / best_cat
    dest = _destinazione_unica(dest_dir, cartella.name, simulate)
    return {
        "source": cartella, "dest": dest, "categoria": best_cat, "azione": "move",
        "motivo": motivo, "ext": "cartella", "size": len(files_interni), "is_dir": True,
    }


def esegui(ops, progress_cb, log_cb, stop_flag):
    """Sposta realmente i file. Ritorna (spostati, errori)."""
    spostati, errori = 0, []
    totale = len(ops)
    for idx, op in enumerate(ops, start=1):
        if stop_flag.is_set():
            log_cb("Esecuzione interrotta dall'utente.")
            break
        src, dest = op["source"], op["dest"]
        progress_cb(idx, totale, src.name)
        try:
            os.makedirs(to_win_long_path(dest.parent), exist_ok=True)
            shutil.move(to_win_long_path(src), to_win_long_path(dest))
            spostati += 1
            log_cb(f"[SPOSTATO] {src.name} -> {dest.parent}")
        except (PermissionError, OSError) as ex:
            errori.append((src.name, str(ex)))
            log_cb(f"[ERRORE] {src.name}: {ex}")
    return spostati, errori


# ==============================================================================
# MANUTENZIONE GUIDATA IA — direttive macchinabili con anteprima dry-run
# ==============================================================================
def _cestino_o_fallback():
    """Ritorna la funzione di cestinamento: send2trash se disponibile, altrimenti None."""
    try:
        from send2trash import send2trash
        return send2trash
    except Exception:
        return None


def _scan_temporanei(root: Path, estensioni, esclusioni):
    """File temporanei nel rispetto delle esclusioni di percorso. Ritorna lista di Path."""
    ext_ok = {e.lower() if e.startswith(".") else "." + e.lower() for e in estensioni}
    excl = [x.lower() for x in esclusioni]
    trovati = []
    for dp, dn, fl in os.walk(root):
        rel = str(Path(dp).relative_to(root)).lower()
        if any(x in rel for x in excl):
            dn[:] = []
            continue
        for fn in fl:
            fp = Path(dp) / fn
            if fp.suffix.lower() in ext_ok:
                trovati.append(fp)
    return trovati


def piano_manutenzione(root: Path, manut: dict, opts: dict) -> list:
    """Dry-run: valuta le direttive SENZA toccare nulla.
    Ritorna una lista di voci {chiave, tipo, titolo, motivo, dettaglio, attiva}."""
    voci = []
    prefix = opts.get("prefix", "_") or "_"

    # --- accorpa_cartelle ---
    for i, acc in enumerate(manut.get("accorpa_cartelle") or []):
        orig = root / acc.get("origine", "")
        dest = root / acc.get("destinazione", "")
        motivo = acc.get("motivo", "")
        titolo = f"Accorpa «{acc.get('origine','?')}» → «{acc.get('destinazione','?')}»"
        if not orig.is_dir():
            voci.append({"chiave": ("accorpa", i), "tipo": "accorpa", "titolo": titolo,
                         "motivo": motivo, "dettaglio": "cartella origine inesistente — verrà saltata",
                         "attiva": False})
            continue
        n_file, size = 0, 0
        for dp, _, fl in os.walk(orig):
            for fn in fl:
                n_file += 1
                try:
                    size += (Path(dp) / fn).stat().st_size
                except OSError:
                    pass
        voci.append({"chiave": ("accorpa", i), "tipo": "accorpa", "titolo": titolo,
                     "motivo": motivo,
                     "dettaglio": f"{n_file} file ({fmt_size(size)}) spostati; la cartella resterà rimossa se vuota",
                     "attiva": n_file > 0 or any(orig.iterdir())})

    # --- rielabora_cartelle ---
    rc = compila_regole(opts["rules"])
    for i, rie in enumerate(manut.get("rielabora_cartelle") or []):
        nome = rie.get("cartella", "")
        cartella = root / nome
        motivo = rie.get("motivo", "")
        titolo = f"Rielabora «{nome}» con le nuove regole"
        if not cartella.is_dir():
            voci.append({"chiave": ("rielabora", i), "tipo": "rielabora", "titolo": titolo,
                         "motivo": motivo, "dettaglio": "cartella inesistente — verrà saltata",
                         "attiva": False})
            continue
        n_file, dest_count = 0, Counter()
        for dp, _, fl in os.walk(cartella):
            for fn in fl:
                n_file += 1
                cat, _m = categoria_file(Path(fn).suffix, fn, opts["sem_attive"], opts["ext_attive"],
                                         rc, path=Path(dp) / fn,
                                         scan_content=opts.get("scan_content", False))
                dest_count[cat] += 1
        top = ", ".join(f"{c}: {n}" for c, n in dest_count.most_common(4))
        voci.append({"chiave": ("rielabora", i), "tipo": "rielabora", "titolo": titolo,
                     "motivo": motivo,
                     "dettaglio": f"{n_file} file da rismistare" + (f" — destinazioni: {top}" if top else ""),
                     "attiva": n_file > 0})

    # --- elimina_vuote ---
    for i, nome in enumerate(manut.get("elimina_vuote") or []):
        cartella = root / nome
        titolo = f"Elimina cartella vuota «{nome}»"
        if not cartella.is_dir():
            det, attiva = "inesistente — verrà saltata", False
        elif any(cartella.iterdir()):
            det, attiva = "NON è vuota: per sicurezza non verrà toccata", False
        else:
            det, attiva = "vuota: verrà rimossa", True
        voci.append({"chiave": ("elimina_vuote", i), "tipo": "elimina_vuote", "titolo": titolo,
                     "motivo": "", "dettaglio": det, "attiva": attiva})

    # --- pulizia_temporanei ---
    pul = manut.get("pulizia_temporanei") or {}
    if pul:
        est = pul.get("estensioni_da_eliminare") or []
        excl = pul.get("escludi_percorsi_contenenti") or []
        trovati = _scan_temporanei(root, est, excl)
        size = 0
        for fp in trovati:
            try:
                size += fp.stat().st_size
            except OSError:
                pass
        cestino = "nel Cestino di Windows" if _cestino_o_fallback() else "nella cartella di recupero «_Cestino_ORDINUM»"
        voci.append({"chiave": ("pulizia", 0), "tipo": "pulizia",
                     "titolo": f"Pulizia temporanei ({', '.join(est) or '—'})",
                     "motivo": pul.get("motivo", ""),
                     "dettaglio": f"{len(trovati)} file ({fmt_size(size)}) spostati {cestino}"
                                  + (f"; esclusi percorsi con: {', '.join(excl)}" if excl else ""),
                     "attiva": len(trovati) > 0})
    return voci


def esegui_manutenzione(root: Path, manut: dict, selezioni: set, opts: dict, log_cb) -> dict:
    """Esegue solo le voci selezionate. selezioni: set di chiavi (tipo, idx). Ritorna riepilogo."""
    prefix = opts.get("prefix", "_") or "_"
    rc = compila_regole(opts["rules"])
    out = {"accorpati": 0, "rielaborati": 0, "eliminate": 0, "cestinati": 0, "errori": []}
    simulate = set()

    def _sposta(src: Path, dest: Path):
        os.makedirs(to_win_long_path(dest.parent), exist_ok=True)
        shutil.move(to_win_long_path(src), to_win_long_path(dest))

    def _pulisci_vuote(base: Path):
        for dp, dn, fl in os.walk(base, topdown=False):
            p = Path(dp)
            try:
                if not any(p.iterdir()):
                    p.rmdir()
                    log_cb(f"[RIMOSSA] cartella vuota {p.name}")
            except OSError:
                pass

    # --- accorpa ---
    for i, acc in enumerate(manut.get("accorpa_cartelle") or []):
        if ("accorpa", i) not in selezioni:
            continue
        orig, dest_dir = root / acc.get("origine", ""), root / acc.get("destinazione", "")
        if not orig.is_dir():
            log_cb(f"[SALTATO] accorpa: {orig.name} inesistente")
            continue
        log_cb(f"Accorpo «{orig.name}» in «{dest_dir.name}» ...")
        for dp, _, fl in os.walk(orig):
            for fn in fl:
                src_f = Path(dp) / fn
                rel = src_f.relative_to(orig)
                dest_f = _destinazione_unica(dest_dir / rel.parent, fn, simulate)
                try:
                    _sposta(src_f, dest_f)
                    out["accorpati"] += 1
                except OSError as ex:
                    out["errori"].append(f"{fn}: {ex}")
                    log_cb(f"[ERRORE] {fn}: {ex}")
        _pulisci_vuote(orig)
        try:
            if not any(orig.iterdir()):
                orig.rmdir()
                log_cb(f"[RIMOSSA] «{orig.name}» ora vuota")
        except OSError:
            pass

    # --- rielabora ---
    for i, rie in enumerate(manut.get("rielabora_cartelle") or []):
        if ("rielabora", i) not in selezioni:
            continue
        cartella = root / rie.get("cartella", "")
        if not cartella.is_dir():
            log_cb(f"[SALTATO] rielabora: {cartella.name} inesistente")
            continue
        log_cb(f"Rielaboro «{cartella.name}» con le nuove regole ...")
        for dp, _, fl in os.walk(cartella):
            for fn in fl:
                src_f = Path(dp) / fn
                try:
                    cat, motivo = categoria_file(src_f.suffix, fn, opts["sem_attive"], opts["ext_attive"],
                                                 rc, path=src_f,
                                                 scan_content=opts.get("scan_content", False))
                    cat = applica_prefisso(cat, prefix)
                    anno = str(datetime.fromtimestamp(src_f.stat().st_mtime).year) if opts["use_year"] else ""
                    dest_dir = root / cat / anno if anno else root / cat
                    if dest_dir == src_f.parent:
                        continue  # resterebbe dove e': nessuna azione utile
                    dest_f = _destinazione_unica(dest_dir, fn, simulate)
                    _sposta(src_f, dest_f)
                    out["rielaborati"] += 1
                    log_cb(f"[RISPOSTATO] {fn} -> {cat}")
                except OSError as ex:
                    out["errori"].append(f"{fn}: {ex}")
                    log_cb(f"[ERRORE] {fn}: {ex}")
        _pulisci_vuote(cartella)
        try:
            if not any(cartella.iterdir()):
                cartella.rmdir()
                log_cb(f"[RIMOSSA] «{cartella.name}» ora vuota")
        except OSError:
            pass

    # --- elimina_vuote ---
    for i, nome in enumerate(manut.get("elimina_vuote") or []):
        if ("elimina_vuote", i) not in selezioni:
            continue
        cartella = root / nome
        try:
            if cartella.is_dir() and not any(cartella.iterdir()):
                cartella.rmdir()
                out["eliminate"] += 1
                log_cb(f"[ELIMINATA] cartella vuota «{nome}»")
            elif cartella.is_dir():
                log_cb(f"[SALTATO] «{nome}» non e' vuota: nessun rischio, nessuna azione")
        except OSError as ex:
            out["errori"].append(f"{nome}: {ex}")

    # --- pulizia temporanei ---
    if ("pulizia", 0) in selezioni and manut.get("pulizia_temporanei"):
        pul = manut["pulizia_temporanei"]
        trovati = _scan_temporanei(root, pul.get("estensioni_da_eliminare") or [],
                                   pul.get("escludi_percorsi_contenenti") or [])
        trash = _cestino_o_fallback()
        if trash:
            for fp in trovati:
                try:
                    trash(str(fp))
                    out["cestinati"] += 1
                except Exception as ex:
                    out["errori"].append(f"{fp.name}: {ex}")
                    log_cb(f"[ERRORE] cestino {fp.name}: {ex}")
            log_cb(f"[CESTINO] {out['cestinati']} file temporanei spostati nel Cestino di Windows")
        else:
            recup = root / (prefix + "Cestino_ORDINUM")
            for fp in trovati:
                try:
                    dest_f = _destinazione_unica(recup, fp.name, simulate)
                    _sposta(fp, dest_f)
                    out["cestinati"] += 1
                except OSError as ex:
                    out["errori"].append(f"{fp.name}: {ex}")
            log_cb(f"[RECUPERO] {out['cestinati']} file spostati in «{recup.name}» "
                   "(send2trash non disponibile): eliminali manualmente quando vuoi")
    return out


PROMPT_IA = """\
================================================================================
RICHIESTA PER L'IA
================================================================================
Sei un assistente esperto di organizzazione file. Qui sotto trovi l'elenco dei
file e delle sottocartelle di una cartella da riordinare.

Proponi regole di classificazione E azioni di manutenzione in formato JSON
con questa struttura (la app le carica direttamente):

{
  "manutenzione": {
    "accorpa_cartelle": [
      {
        "origine": "<cartella esistente da unificare>",
        "destinazione": "<cartella che accoglie il contenuto>",
        "motivo": "<perche' conviene accorpare>"
      }
    ],
    "rielabora_cartelle": [
      {
        "cartella": "<cartella @@PREF@@... il cui contenuto va rismistato>",
        "motivo": "<cosa contiene di incoerente e dove dovrebbe andare>"
      }
    ],
    "elimina_vuote": ["<cartella vuota da rimuovere>"],
    "pulizia_temporanei": {
      "estensioni_da_eliminare": [".tmp", ".log"],
      "escludi_percorsi_contenenti": ["_files", "node_modules", ".git"],
      "motivo": "<quali residui elimina e cosa preserva>"
    }
  },
  "regole": {
    "sem_file": {
      "<_Categoria_Destinazione>": "<regex Python, case-insensitive, sul nome del file>"
    },
    "estensioni": {
      "<_Categoria_Destinazione>": [".ext1", ".ext2"]
    },
    "cartelle": {
      "<_Categoria_Destinazione>": ["parola_chiave1", "parola chiave 2"]
    },
    "ext_map_cartelle": {
      ".ext": "<_Categoria_Destinazione>"
    },
    "raggruppamenti": {
      "<_Categoria>": "<regex con gruppo di cattura ( )>"
    }
  }
}

Requisiti per le REGOLE:
- I nomi delle categorie iniziano con "_" e usano "_" al posto degli spazi;
  sottocartelle ammesse con "/" (es. "_Lavoro/Documenti").
- sem_file: la regex viene cercata (re.search) nel nome del file. Per evitare
  falsi positivi racchiudi le parole chiave tra (?:^|[^a-z0-9]) e (?:[^a-z0-9]|$).
- cartelle: parole chiave minuscole; quelle <= 4 caratteri sono cercate come
  parola intera.
- Estensioni sempre minuscole e con il punto.
- raggruppamenti (opzionale, molto utile): serve a creare SOTTOCARTELLE DINAMICHE
  dentro una categoria, estraendo un'entita' dal nome del file — clienti, fornitori,
  numeri di pratica, progetti. La regex deve avere un gruppo di cattura ( ) il cui
  contenuto diventa il nome della sottocartella (l'eventuale anno resta dopo).
  Guarda la sezione TOKEN RICORRENTI: se una parola (es. un cliente o fornitore)
  ricorre in piu' file della stessa categoria, proponi il raggruppamento.
  Esempio: se molti file sono 'fattura_enel_2024.pdf', 'fattura_enel_2025.pdf',
  'bolletta_enel.pdf' ecc. -> {"_Amministrazione_Fatture": "(?:^|[^a-z0-9])(enel|vodafone|tim)(?:[^a-z0-9]|$)"}
  oppure piu' generale: {"_Lavoro_Progetti": "cliente[\\s_-]?([a-z0-9]+)"}.
  Attenzione: il gruppo catturato deve essere breve e significativo (max ~40 caratteri).

Requisiti per la MANUTENZIONE (ometti le chiavi che non servono):
- accorpa_cartelle: solo per cartelle che esistono davvero (vedi sezioni sotto)
  e che hanno contenuti sovrapponibili. Il contenuto di origine viene spostato
  nella destinazione e l'origine rimossa se resta vuota.
- rielabora_cartelle: per le cartelle col prefisso "@@PREF@@" create da riordini
  precedenti il cui contenuto e' incoerente o andrebbe redistribuito: la app
  rismistera' ogni file applicando le NUOVE regole che proponi.
- elimina_vuote: solo cartelle davvero vuote; la app ricontrolla prima di
  rimuovere, quindi zero rischi.
- pulizia_temporanei: elenca in estensioni_da_eliminare SOLO le estensioni dei
  residui che hai visto nella sezione FILE TEMPORANEI e che e' sicuro rimuovere
  (i file finiscono nel Cestino, recuperabili). Usa escludi_percorsi_contenenti
  per proteggere percorsi utili (es. "_files" delle pagine web salvate, dove un
  ".download" potrebbe essere parte dei file della pagina).

PRIMA del JSON scrivi 3-5 righe di spiegazione per l'utente: perche' proponi
quelle manutenzioni e quelle regole. Poi il JSON in un blocco ```json ... ```
(la app lo estrae automaticamente).
================================================================================
CONTENUTO DELLA CARTELLA: @@ROOT@@
================================================================================
"""


def estensioni_temporanee():
    """Estensioni dei file temporanei/residuali (dalla categoria predefinita)."""
    try:
        return set(default_rules()["estensioni"].get("_Temporanei_Da_Eliminare",
                     [".tmp", ".bak", ".log", ".old", ".part", ".crdownload", ".download", ".swp"]))
    except Exception:
        return {".tmp", ".bak", ".log", ".old", ".part", ".crdownload", ".download", ".swp"}


def genera_report_ia(root: Path, prefix: str = "_", max_nomi_file: int = 400,
                     max_file_per_cartella: int = 30, max_temp: int = 40) -> str:
    """Crea un report testuale della cartella + prompt per far proporre regole a un'IA.
    Include le cartelle di destinazione gia' esistenti (prefisso) e i file temporanei."""
    prefix = prefix or "_"
    files, dirs, dest_dirs = [], [], []
    ext_count = Counter()
    for e in sorted(root.iterdir(), key=lambda x: x.name.lower()):
        try:
            if e.is_file() and e.name not in ESCLUDI_SEMPRE:
                files.append(e)
                ext_count[e.suffix.lower() or "(nessuna)"] += 1
            elif e.is_dir():
                if e.name.startswith(prefix):
                    dest_dirs.append(e)
                else:
                    dirs.append(e)
        except OSError:
            pass

    out = [PROMPT_IA.replace("@@ROOT@@", str(root)).replace("@@PREF@@", prefix)]
    out.append(f"FILE SCIOLTI ({len(files)} totali)")
    out.append("Estensioni: " + (", ".join(f"{e}:{n}" for e, n in ext_count.most_common()) or "-"))
    out.append("")
    nomi = [f.name for f in files]
    if len(nomi) > max_nomi_file:
        out.append(f"(mostrati {max_nomi_file} nomi su {len(nomi)})")
    out.extend(nomi[:max_nomi_file])
    out.append("")

    out.append(f"CARTELLE DI DESTINAZIONE ESISTENTI col prefisso '{prefix}' ({len(dest_dirs)} totali)")
    if not dest_dirs:
        out.append("(nessuna: la cartella non e' ancora stata riordinata)")
    for d in dest_dirs:
        n_file, ext_c = 0, Counter()
        esempi = []
        for _, _, fl in os.walk(d):
            n_file += len(fl)
            for fn in fl:
                ext_c[Path(fn).suffix.lower()] += 1
                if len(esempi) < 15:
                    esempi.append(fn)
        top = ", ".join(f"{e}:{n}" for e, n in ext_c.most_common(4))
        out.append(f"[DEST] {d.name}  ({n_file} file; {top or 'vuota'})")
        for fn in esempi:
            out.append(f"       - {fn}")
    out.append("")

    out.append(f"SOTTOCARTELLE ({len(dirs)} totali)")
    for d in dirs:
        n_file, ext_c = 0, Counter()
        for _, _, fl in os.walk(d):
            n_file += len(fl)
            for fn in fl:
                ext_c[Path(fn).suffix.lower()] += 1
        top = ", ".join(f"{e}:{n}" for e, n in ext_c.most_common(4))
        out.append(f"[DIR] {d.name}  ({n_file} file; {top or 'vuota'})")
        esempi = []
        for _, _, fl in os.walk(d):
            esempi.extend(fl)
            if len(esempi) >= max_file_per_cartella:
                break
        for fn in esempi[:max_file_per_cartella]:
            out.append(f"      - {fn}")
    out.append("")

    # token ricorrenti nei nomi: indizi di clienti/fornitori/pratiche per i raggruppamenti
    tok_count, tok_files = Counter(), 0
    stop_tok = {"file", "documento", "documenti", "scan", "copia", "nuovo", "nuova",
                "final", "finale", "bozza", "image", "photo", "video", "vers", "version",
                "compressed", "download", "backup", "senza", "della", "delle"}
    nomi_per_token = list(nomi)
    for d in dirs + dest_dirs:
        for _, _, fl in os.walk(d):
            nomi_per_token.extend(fl[:20])
    for fn in nomi_per_token:
        toks = set()
        for tok in re.split(r"[^a-z0-9]+", Path(fn).stem.lower()):
            if len(tok) >= 4 and not tok.isdigit() and tok not in stop_tok:
                toks.add(tok)
        for tok in toks:
            tok_count[tok] += 1
    ricorrenti = [(t, n) for t, n in tok_count.most_common(60) if n >= 3][:30]
    out.append("")
    out.append("TOKEN RICORRENTI NEI NOMI FILE (indizi per raggruppamenti)")
    if ricorrenti:
        out.append("Parole che compaiono in almeno 3 file diversi — possibili clienti, "
                   "fornitori, progetti o pratiche ricorrenti:")
        out.append(", ".join(f"{t} ({n})" for t, n in ricorrenti))
    else:
        out.append("(nessun token ricorrente significativo)")

    # file temporanei/residuali: scansione ricorsiva di tutta la cartella
    ext_temp = estensioni_temporanee()
    temp_count, temp_size, temp_esempi = Counter(), 0, []
    for dp, _, fl in os.walk(root):
        for fn in fl:
            if Path(fn).suffix.lower() in ext_temp:
                temp_count[Path(fn).suffix.lower()] += 1
                try:
                    temp_size += (Path(dp) / fn).stat().st_size
                except OSError:
                    pass
                if len(temp_esempi) < max_temp:
                    temp_esempi.append(str((Path(dp) / fn).relative_to(root)))
    n_temp = sum(temp_count.values())
    out.append(f"FILE TEMPORANEI/RESIDUALI ({n_temp} totali, {fmt_size(temp_size)})")
    if not n_temp:
        out.append("(nessuno trovato)")
    else:
        out.append("Per estensione: " + ", ".join(f"{e}:{n}" for e, n in temp_count.most_common()))
        for rel in temp_esempi:
            out.append(f"      - {rel}")
        if n_temp > max_temp:
            out.append(f"      (... altri {n_temp - max_temp})")
    return "\n".join(out)


def fmt_size(n):
    for u in ("B", "KB", "MB", "GB"):
        if n < 1024 or u == "GB":
            return f"{n:.0f} {u}" if u == "B" else f"{n:.1f} {u}"
        n /= 1024


# ==============================================================================
# GUI PySide6 — ORDINUM
# ==============================================================================
from PySide6.QtCore import Qt, QTimer, QSize, QEvent
from PySide6.QtGui import QIcon, QFont, QColor, QPixmap, QPainter
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QFrame, QLabel, QPushButton, QCheckBox, QRadioButton,
    QLineEdit, QFileDialog, QMessageBox, QProgressBar, QTableWidget, QTableWidgetItem,
    QHeaderView, QTabWidget, QScrollArea, QTextEdit, QPlainTextEdit, QStackedWidget,
    QHBoxLayout, QVBoxLayout, QSplitter, QSizePolicy, QDialog, QAbstractItemView,
)

CHECK_IMG = str(asset_path("check.png")).replace("\\", "/")


def qss() -> str:
    return f"""
* {{
    font-family: "Segoe UI";
    font-size: 13px;
    color: {TEXT};
}}
QMainWindow, QDialog {{ background: {BG}; }}
QWidget#content {{ background: {BG}; }}
QLabel {{ background: transparent; }}
QLabel#muted {{ color: {MUTED}; }}
QLabel#h1 {{ font-size: 20px; font-weight: 600; color: {TEXT}; }}
QLabel#sub {{ color: {MUTED}; font-size: 13px; }}
QLabel#section {{ font-weight: 600; font-size: 13px; color: {TEXT}; }}
QLabel#statVal {{ font-size: 15px; font-weight: 600; color: {TEXT}; }}

/* ---------- sidebar ---------- */
QWidget#sidebar {{ background: {NAVY}; }}
QWidget#sidebar QLabel {{ color: #C9D8EA; }}
QLabel#appName {{ color: #FFFFFF; font-size: 16px; font-weight: 600; }}
QLabel#appSub {{ color: {AZURE}; font-size: 11px; }}
QLabel#footerVer {{ color: #5B7290; font-size: 11px; }}
QLabel#footerBrand {{ color: {AZURE}; font-size: 12px; font-weight: 600; }}
QPushButton#nav {{
    background: transparent; color: #C9D8EA; border: none; border-radius: 6px;
    padding: 8px 12px; text-align: left; font-size: 13px;
}}
QPushButton#nav:hover {{ background: {NAVY_LIGHT}; color: #FFFFFF; }}
QPushButton#nav[active="true"] {{ background: {NAVY_ACTIVE}; color: #FFFFFF; font-weight: 600; }}

/* ---------- bottoni ---------- */
QPushButton {{
    background: #FFFFFF; border: 1px solid {BORDER}; border-radius: 6px;
    padding: 6px 14px; color: {TEXT};
}}
QPushButton:hover {{ background: #EDF3FA; border-color: {AZURE}; }}
QPushButton:pressed {{ background: #DCEAF8; }}
QPushButton:disabled {{ color: #9AA7B5; background: #EDF1F6; border-color: #E4EAF1; }}
QPushButton[kind="primary"] {{
    background: {BLUE}; color: #FFFFFF; border: none; font-weight: 600;
}}
QPushButton[kind="primary"]:hover {{ background: #2B72D0; }}
QPushButton[kind="primary"]:pressed {{ background: #2565B8; }}
QPushButton[kind="primary"]:disabled {{ background: #B8CDEA; color: #EFF5FD; }}
QPushButton[kind="success"] {{
    background: {GREEN}; color: #FFFFFF; border: none; font-weight: 600;
}}
QPushButton[kind="success"]:hover {{ background: #27945A; }}
QPushButton[kind="success"]:disabled {{ background: #B5D9C5; color: #F0F8F3; }}
QPushButton[kind="purple"] {{
    background: {PURPLE}; color: #FFFFFF; border: none; font-weight: 600;
}}
QPushButton[kind="purple"]:hover {{ background: #5F4FBF; }}
QPushButton[kind="neutral"] {{ background: #E9EEF5; border: none; }}
QPushButton[kind="neutral"]:hover {{ background: #D9E3EE; }}
QPushButton[kind="ghost"] {{ background: transparent; color: {BLUE}; border: none; }}
QPushButton[kind="ghost"]:hover {{ background: #E8F1FD; }}
QPushButton[kind="link"] {{ background: transparent; color: {BLUE}; border: none; padding: 2px 6px; }}
QPushButton[kind="link"]:hover {{ text-decoration: underline; background: transparent; }}

/* ---------- input ---------- */
QLineEdit {{
    background: #FFFFFF; border: 1px solid {BORDER}; border-radius: 6px;
    padding: 6px 10px; selection-background-color: {AZURE};
}}
QLineEdit:focus {{ border: 1px solid {AZURE}; }}

/* ---------- checkbox ---------- */
QCheckBox {{ spacing: 8px; background: transparent; }}
QCheckBox::indicator {{
    width: 16px; height: 16px; border-radius: 4px;
    border: 1px solid #AEB9C7; background: #FFFFFF;
}}
QCheckBox::indicator:hover {{ border-color: {AZURE}; }}
QCheckBox::indicator:checked {{
    background: {AZURE}; border-color: {AZURE};
    image: url({CHECK_IMG});
}}

/* ---------- scrollbar ---------- */
QScrollBar:vertical {{
    background: transparent; width: 10px; margin: 2px;
}}
QScrollBar::handle:vertical {{
    background: #C2CDDA; border-radius: 4px; min-height: 28px;
}}
QScrollBar::handle:vertical:hover {{ background: #9FB0C4; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar:horizontal {{
    background: transparent; height: 10px; margin: 2px;
}}
QScrollBar::handle:horizontal {{
    background: #C2CDDA; border-radius: 4px; min-width: 28px;
}}
QScrollBar::handle:horizontal:hover {{ background: #9FB0C4; }}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0; }}
QScrollArea {{ border: none; background: transparent; }}

/* ---------- tab ---------- */
QTabWidget::pane {{ border: none; background: transparent; }}
QTabBar::tab {{
    background: transparent; color: {MUTED}; padding: 6px 12px;
    border-bottom: 2px solid transparent; margin-right: 2px;
}}
QTabBar::tab:selected {{ color: {BLUE}; border-bottom: 2px solid {AZURE}; font-weight: 600; }}
QTabBar::tab:hover:!selected {{ color: {TEXT}; }}

/* ---------- tabella ---------- */
QTableWidget {{
    background: #FFFFFF; border: 1px solid {BORDER}; border-radius: 8px;
    gridline-color: transparent; selection-background-color: #DCEBFD;
    selection-color: {TEXT}; alternate-background-color: #F7FAFD;
}}
QTableWidget::item {{ padding: 4px 8px; border: none; }}
QHeaderView::section {{
    background: #F0F4F9; color: {MUTED}; border: none; border-bottom: 1px solid {BORDER};
    padding: 6px 8px; font-weight: 600; font-size: 12px;
}}

/* ---------- progress ---------- */
QProgressBar {{
    background: #E3E9F1; border: none; border-radius: 4px; height: 8px;
    text-align: center; color: transparent;
}}
QProgressBar::chunk {{ background: {AZURE}; border-radius: 4px; }}
QProgressBar[done="true"]::chunk {{ background: {GREEN}; }}

/* ---------- log / testo ---------- */
QTextEdit#log, QPlainTextEdit#log {{
    background: #0F1B2A; color: #CFE3F7; border: none; border-radius: 8px;
    font-family: Consolas; font-size: 12px; padding: 6px;
    selection-background-color: #2A4A6B;
}}
QPlainTextEdit#rules, QTextEdit#rules {{
    background: #FBFCFE; border: 1px solid {BORDER}; border-radius: 8px;
    font-family: Consolas; font-size: 12px; padding: 6px;
}}
QPlainTextEdit#rules:focus, QTextEdit#rules:focus {{ border-color: {AZURE}; }}

/* ---------- card ---------- */
QFrame#card {{
    background: #FFFFFF; border: 1px solid {BORDER}; border-radius: 10px;
}}

QSplitter::handle {{ background: transparent; width: 10px; }}
QToolTip {{ background: {NAVY}; color: #FFFFFF; border: none; padding: 4px 8px; }}
QMessageBox QLabel {{ font-size: 13px; }}
"""


def btn(text, kind=None, on_click=None, parent=None):
    b = QPushButton(text, parent)
    if kind:
        b.setProperty("kind", kind)
    if on_click:
        b.clicked.connect(on_click)
    b.setCursor(Qt.PointingHandCursor)
    return b


def card_layout(parent_layout):
    """Crea una card bianca con margini interni; ritorna (frame, layout)."""
    f = QFrame()
    f.setObjectName("card")
    lay = QVBoxLayout(f)
    lay.setContentsMargins(12, 10, 12, 10)
    lay.setSpacing(6)
    parent_layout.addWidget(f)
    return f, lay


class RulesCheckTab(QScrollArea):
    """Tab scrollabile con checkbox per una famiglia di regole."""

    def __init__(self, labels):
        super().__init__()
        self.setWidgetResizable(True)
        inner = QWidget()
        self.vbox = QVBoxLayout(inner)
        self.vbox.setContentsMargins(4, 4, 4, 4)
        self.vbox.setSpacing(2)
        self.boxes = {}
        for key, label in labels:
            cb = QCheckBox(label)
            cb.setChecked(True)
            self.boxes[key] = cb
            self.vbox.addWidget(cb)
        self.vbox.addStretch(1)
        self.setWidget(inner)

    def set_all(self, v):
        for cb in self.boxes.values():
            cb.setChecked(v)


# ==============================================================================
# MAIN WINDOW
# ==============================================================================
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} — {APP_SUBTITLE}")
        self.resize(1180, 760)
        self.setMinimumSize(1020, 640)

        ico = asset_path("ordinum.ico")
        if ico.exists():
            self.setWindowIcon(QIcon(str(ico)))

        self.ops = []
        self.saltati = []
        self.worker = None
        self.stop_flag = threading.Event()
        self.queue = queue.Queue()
        self.last_log_path = None

        self.rules = default_rules()
        rp = rules_file_path()
        if rp.exists():
            try:
                self.rules = carica_regole(rp)
            except Exception as ex:
                QMessageBox.warning(self, "Regole",
                                    f"Impossibile leggere {rp}:\n{ex}\n\nVerranno usate le regole predefinite.")

        self._build_ui()
        self._apply_titlebar_color()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._poll_queue)
        self.timer.start(80)

    # ---------------- chrome ----------------
    def _apply_titlebar_color(self):
        """Barra del titolo blu notte su Windows 11 (ignorato altrove)."""
        if os.name != "nt":
            return
        try:
            import ctypes
            hwnd = int(self.winId())
            colorref = 0x003E2817  # navy #17283E in BGR
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, 35, ctypes.byref(ctypes.c_int(colorref)), 4)  # CAPTION_COLOR
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, 34, ctypes.byref(ctypes.c_int(0x00FFFFFF)), 4)  # TEXT_COLOR
        except Exception:
            pass

    def _build_ui(self):
        central = QWidget()
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        self.setCentralWidget(central)

        # ---------- sidebar ----------
        sb = QWidget()
        sb.setObjectName("sidebar")
        sb.setFixedWidth(205)
        sl = QVBoxLayout(sb)
        sl.setContentsMargins(14, 16, 14, 10)
        sl.setSpacing(2)

        head = QHBoxLayout()
        head.setSpacing(8)
        png = asset_path("ordinum.png")
        if png.exists():
            logo = QLabel()
            logo.setPixmap(QPixmap(str(png)).scaled(34, 34, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            head.addWidget(logo)
        name_col = QVBoxLayout()
        name_col.setSpacing(0)
        ln = QLabel(APP_NAME)
        ln.setObjectName("appName")
        ls = QLabel(APP_SUBTITLE)
        ls.setObjectName("appSub")
        name_col.addWidget(ln)
        name_col.addWidget(ls)
        head.addLayout(name_col)
        head.addStretch(1)
        sl.addLayout(head)
        sl.addSpacing(18)

        self.nav = {}
        for key, label in [
            ("organizza", "⌂  Organizza cartella"),
            ("regole",    "☰  Regole"),
            ("impost",    "⚙  Impostazioni"),
            ("log",       "≡  Log e attività"),
            ("aiuto",     "?  Aiuto"),
        ]:
            b = btn(label, on_click=lambda _=False, k=key: self.show_page(k))
            b.setObjectName("nav")
            b.setProperty("kind", None)
            sl.addWidget(b)
            self.nav[key] = b
        sl.addStretch(1)
        fv = QLabel(f"{APP_NAME} v{APP_VERSION}")
        fv.setObjectName("footerVer")
        fv.setAlignment(Qt.AlignCenter)
        fb = QLabel("LeonanoLabs")
        fb.setObjectName("footerBrand")
        fb.setAlignment(Qt.AlignCenter)
        sl.addWidget(fv)
        sl.addWidget(fb)
        root.addWidget(sb)

        # ---------- pagine ----------
        self.pages = QStackedWidget()
        self.pages.setObjectName("content")
        root.addWidget(self.pages, 1)

        self.page_organizza = OrganizzaPage(self)
        self.page_regole = RegolePage(self)
        self.page_impost = ImpostazioniPage(self)
        self.page_log = LogPage(self)
        self.page_aiuto = AiutoPage(self)
        for w in (self.page_organizza, self.page_regole, self.page_impost,
                  self.page_log, self.page_aiuto):
            self.pages.addWidget(w)
        self.show_page("organizza")

    def show_page(self, key):
        mapping = {
            "organizza": self.page_organizza, "regole": self.page_regole,
            "impost": self.page_impost, "log": self.page_log, "aiuto": self.page_aiuto,
        }
        self.pages.setCurrentWidget(mapping[key])
        for k, b in self.nav.items():
            b.setProperty("active", k == key)
            b.style().unpolish(b)
            b.style().polish(b)

    # ---------------- stato/log condivisi ----------------
    def log(self, text):
        line = f"{datetime.now():%H:%M:%S}  {text}"
        self.page_organizza.append_log(line)
        self.page_log.append_log(line)

    def log_clear(self):
        self.page_organizza.clear_log()
        self.page_log.clear_log()

    def write_log_file(self, root):
        try:
            p = root / f"_log_riordino_{datetime.now():%Y%m%d_%H%M%S}.txt"
            p.write_text(self.page_log.get_log(), encoding="utf-8")
            self.last_log_path = p
        except OSError:
            pass

    def get_opts(self):
        p = self.page_organizza
        return {
            "mode_files": p.chk_files.isChecked(),
            "mode_folders": p.chk_folders.isChecked(),
            "use_year": p.chk_year.isChecked(),
            "detect_dup": p.chk_dup.isChecked(),
            "sem_attive": {c for c, cb in p.tab_file.boxes.items() if cb.isChecked()},
            "ext_attive": {c for c, cb in p.tab_ext.boxes.items() if cb.isChecked()},
            "fld_attive": {c for c, cb in p.tab_cart.boxes.items() if cb.isChecked()},
            "rules": self.rules,
            "prefix": (p.prefix_edit.text().strip() or "_"),
            "scan_content": p.chk_content.isChecked(),
        }

    def validate(self):
        root = Path(self.page_organizza.dir_edit.text().strip().strip('"'))
        if not root.is_dir():
            QMessageBox.critical(self, "Errore", "Seleziona una cartella valida.")
            return None
        o = self.get_opts()
        if not o["mode_files"] and not o["mode_folders"]:
            QMessageBox.critical(self, "Errore", "Attiva almeno una modalità: file o sottocartelle.")
            return None
        if re.search(r'[/\\:*?"<>|]', o["prefix"]):
            QMessageBox.critical(self, "Errore", 'Il prefisso contiene caratteri non validi (/ \\ : * ? " < > |).')
            return None
        return root, o

    def set_busy(self, busy, running=False):
        p = self.page_organizza
        st = not busy
        p.btn_analyze.setEnabled(st)
        p.btn_report.setEnabled(st)
        p.btn_run.setEnabled(st and bool(self.ops))
        p.btn_stop.setEnabled(running)
        p.progress.setVisible(busy)
        if not busy:
            p.progress.setProperty("done", True)
            p.progress.style().unpolish(p.progress)
            p.progress.style().polish(p.progress)

    # ---------------- azioni ----------------
    def start_analyze(self):
        v = self.validate()
        if not v:
            return
        root, opts = v
        self.stop_flag.clear()
        self.ops, self.saltati = [], []
        self.page_organizza.reset_preview()
        self.log_clear()
        self.log(f"Analisi di {root} ...")
        self.set_busy(True, running=True)

        def worker():
            try:
                ops, saltati = analizza(
                    root, opts,
                    lambda c, t, n: self.queue.put(("prog", c, t, n)),
                    lambda m: self.queue.put(("log", m)),
                    self.stop_flag,
                )
                self.queue.put(("done_analyze", ops, saltati, root))
            except Exception as ex:
                self.queue.put(("fatal", str(ex)))

        self.worker = threading.Thread(target=worker, daemon=True)
        self.worker.start()

    def start_run(self):
        if not self.ops:
            return
        r = QMessageBox.question(
            self, "Conferma",
            f"Verranno spostati {len(self.ops)} elementi nella cartella di lavoro.\n"
            "Questa operazione modifica davvero i file. Continuare?")
        if r != QMessageBox.Yes:
            return
        self.stop_flag.clear()
        self.set_busy(True, running=True)
        self.log("=== ESECUZIONE REALE ===")

        ops = list(self.ops)

        def worker():
            try:
                sp, err = esegui(
                    ops,
                    lambda c, t, n: self.queue.put(("prog", c, t, n)),
                    lambda m: self.queue.put(("log", m)),
                    self.stop_flag,
                )
                self.queue.put(("done_run", sp, err))
            except Exception as ex:
                self.queue.put(("fatal", str(ex)))

        self.worker = threading.Thread(target=worker, daemon=True)
        self.worker.start()

    def start_report(self):
        root = Path(self.page_organizza.dir_edit.text().strip().strip('"'))
        if not root.is_dir():
            QMessageBox.critical(self, "Errore", "Seleziona una cartella valida.")
            return
        self.stop_flag.clear()
        self.set_busy(True, running=True)
        self.log(f"Generazione report IA per {root} ...")

        def worker():
            try:
                pref = self.page_organizza.prefix_edit.text().strip() or "_"
                self.queue.put(("done_report", genera_report_ia(root, pref)))
            except Exception as ex:
                self.queue.put(("fatal", str(ex)))

        self.worker = threading.Thread(target=worker, daemon=True)
        self.worker.start()

    # ---------------- coda ----------------
    def _poll_queue(self):
        try:
            while True:
                msg = self.queue.get_nowait()
                kind = msg[0]
                if kind == "prog":
                    _, c, t, n = msg
                    self.page_organizza.progress.setMaximum(max(t, 1))
                    self.page_organizza.progress.setValue(c)
                    self.page_organizza.lbl_prog.setText(f"{c}/{t}  {n}")
                elif kind == "log":
                    self.log(msg[1])
                elif kind == "done_analyze":
                    self._finish_analyze(msg[1], msg[2], msg[3])
                elif kind == "done_run":
                    self._finish_run(msg[1], msg[2])
                elif kind == "done_report":
                    self.set_busy(False)
                    self.log("Report IA generato.")
                    ReportDialog(self, msg[1]).exec()
                elif kind == "fatal":
                    self.set_busy(False)
                    QMessageBox.critical(self, "Errore", msg[1])
        except queue.Empty:
            pass

    def _finish_analyze(self, ops, saltati, root):
        self.ops, self.saltati = ops, saltati
        self.set_busy(False)
        self.page_organizza.fill_table(ops, saltati, root)

        n_dup = sum(1 for o in ops if o["azione"] == "dup")
        tot_size = sum(o["size"] for o in ops if not o["is_dir"])
        self.page_organizza.set_stats(len(ops), n_dup, len(saltati), fmt_size(tot_size))

        per_cat = Counter(o["categoria"] for o in ops)
        self.log("Per categoria: " + (", ".join(f"{k}={v}" for k, v in per_cat.most_common()) or "-"))
        self.write_log_file(root)
        self.log(f"Analisi completata: {len(ops)} operazioni pianificate, {len(saltati)} saltati.")
        self.page_organizza.lbl_prog.setText(f"Operazione completata — {len(ops)} elementi analizzati")

    def _finish_run(self, spostati, errori):
        self.set_busy(False)
        self.ops = []
        self.log(f"Completato: {spostati} spostati, {len(errori)} errori.")
        self.page_organizza.lbl_prog.setText(f"Completato: {spostati} spostati, {len(errori)} errori.")
        if errori:
            QMessageBox.warning(self, "Completato con errori",
                                f"{spostati} spostati, {len(errori)} errori. Vedi log.")
        else:
            QMessageBox.information(self, "Completato", f"{spostati} elementi spostati.")

    def on_rules_saved(self, rules):
        self.rules = rules
        try:
            salva_regole(rules, rules_file_path())
        except OSError as ex:
            QMessageBox.warning(self, "Regole", f"Regole applicate ma non salvate su file:\n{ex}")
        self.page_organizza.rebuild_rule_tabs()
        self.log("Regole aggiornate.")

    def open_log_file(self):
        if self.last_log_path and self.last_log_path.exists():
            if os.name == "nt":
                os.startfile(self.last_log_path)  # type: ignore[attr-defined]
            else:
                import subprocess
                subprocess.Popen(["xdg-open", str(self.last_log_path)],
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            QMessageBox.information(self, "Log", "Nessun file di log disponibile.")


# ==============================================================================
# PAGINA ORGANIZZA
# ==============================================================================
class OrganizzaPage(QWidget):
    def __init__(self, mw):
        super().__init__()
        self.mw = mw
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 12)
        root.setSpacing(8)

        # header
        h = QHBoxLayout()
        h.setSpacing(10)
        t = QLabel("Organizza i tuoi file")
        t.setObjectName("h1")
        st = QLabel("Riordina e organizza automaticamente secondo le tue regole.")
        st.setObjectName("sub")
        h.addWidget(t)
        h.addWidget(st, 0, Qt.AlignBottom)
        h.addStretch(1)
        h.addWidget(btn("⬇  Download", "ghost", lambda: self.dir_edit.setText(str(Path.home() / "Downloads"))))
        h.addWidget(btn("📄  Documenti", "ghost", lambda: self.dir_edit.setText(str(Path.home() / "Documents"))))
        root.addLayout(h)

        # cartella
        row = QHBoxLayout()
        row.setSpacing(8)
        lbl = QLabel("Cartella da organizzare")
        lbl.setObjectName("muted")
        self.dir_edit = QLineEdit()
        self.dir_edit.setPlaceholderText("Seleziona o incolla il percorso della cartella…")
        row.addWidget(lbl)
        row.addWidget(self.dir_edit, 1)
        row.addWidget(btn("Sfoglia…", "neutral", self.browse))
        root.addLayout(row)

        # azioni
        act = QHBoxLayout()
        act.setSpacing(8)
        self.btn_analyze = btn("🔍  Analizza cartella", "primary", mw.start_analyze)
        self.btn_run = btn("▶  Esegui riordino", "success", mw.start_run)
        self.btn_run.setEnabled(False)
        self.btn_report = btn("✨  Report per IA", "purple", mw.start_report)
        self.btn_stop = btn("✖  Annulla", "neutral", lambda: mw.stop_flag.set())
        self.btn_stop.setEnabled(False)
        act.addWidget(self.btn_analyze)
        act.addWidget(self.btn_run)
        act.addWidget(self.btn_report)
        act.addWidget(self.btn_stop)
        act.addStretch(1)
        root.addLayout(act)

        # progress (nascosta di default)
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(8)
        root.addWidget(self.progress)
        self.lbl_prog = QLabel("Pronto.")
        self.lbl_prog.setObjectName("muted")
        root.addWidget(self.lbl_prog)

        # corpo
        body = QHBoxLayout()
        body.setSpacing(10)
        root.addLayout(body, 1)

        # ---- colonna sinistra ----
        left = QVBoxLayout()
        left.setSpacing(8)
        leftw = QWidget()
        leftw.setLayout(left)
        leftw.setFixedWidth(280)
        body.addWidget(leftw)

        f, lay = card_layout(left)
        t = QLabel("Cosa organizzare")
        t.setObjectName("section")
        lay.addWidget(t)
        self.chk_files = QCheckBox("File sciolti nella cartella")
        self.chk_files.setChecked(True)
        self.chk_folders = QCheckBox("Sottocartelle (intera cartella)")
        self.chk_year = QCheckBox("Sottocartella per anno")
        self.chk_year.setChecked(True)
        self.chk_dup = QCheckBox("Rileva duplicati (SHA-256)")
        self.chk_dup.setChecked(True)
        lay.addWidget(self.chk_files)
        lay.addWidget(self.chk_folders)
        sepw = QFrame()
        sepw.setFrameShape(QFrame.HLine)
        sepw.setStyleSheet(f"color: {BORDER}; background: {BORDER}; max-height: 1px; border: none;")
        lay.addWidget(sepw)
        lay.addWidget(self.chk_year)
        lay.addWidget(self.chk_dup)
        self.chk_content = QCheckBox("Analizza contenuto documenti (lento)")
        self.chk_content.setChecked(False)
        self.chk_content.setToolTip(
            "Se il nome non corrisponde a nessuna regola, cerca le parole chiave\n"
            "nelle prime pagine di pdf/docx/txt/csv/md/html/xml/json/eml.\n"
            "Più accurato ma più lento.")
        lay.addWidget(self.chk_content)
        prow = QHBoxLayout()
        plab = QLabel("Prefisso cartelle")
        plab.setObjectName("muted")
        self.prefix_edit = QLineEdit("_")
        self.prefix_edit.setFixedWidth(50)
        self.prefix_edit.setMaxLength(4)
        self.prefix_edit.setToolTip("Prefisso delle cartelle di destinazione (default: _)")
        prow.addWidget(plab)
        prow.addWidget(self.prefix_edit)
        prow.addStretch(1)
        lay.addLayout(prow)

        f, lay = card_layout(left)
        head = QHBoxLayout()
        t = QLabel("Regole")
        t.setObjectName("section")
        head.addWidget(t)
        head.addStretch(1)
        head.addWidget(btn("Tutte", "link", lambda: self._set_all_rules(True)))
        head.addWidget(btn("Nessuna", "link", lambda: self._set_all_rules(False)))
        lay.addLayout(head)
        self.rule_tabs = QTabWidget()
        self.rule_tabs.setDocumentMode(True)
        lay.addWidget(self.rule_tabs, 1)
        rowb = QHBoxLayout()
        rowb.addWidget(btn("Modifica regole…", "ghost", lambda: mw.show_page("regole")))
        rowb.addWidget(btn("Ripristina", "ghost", self.ripristina))
        rowb.addStretch(1)
        lay.addLayout(rowb)
        left.addStretch(1)
        self.rebuild_rule_tabs()

        # ---- colonna destra ----
        right = QVBoxLayout()
        right.setSpacing(8)
        body.addLayout(right, 1)

        # tabella anteprima + stato vuoto
        table_card, tlay = card_layout(right)
        hh = QHBoxLayout()
        t = QLabel("Anteprima operazioni")
        t.setObjectName("section")
        hh.addWidget(t)
        hh.addStretch(1)
        self.lbl_stats = QLabel("Nessuna analisi")
        self.lbl_stats.setObjectName("muted")
        hh.addWidget(self.lbl_stats)
        tlay.addLayout(hh)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["Elemento", "Destinazione", "Tipo", "Dim./File", "Motivo"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Interactive)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.Stretch)
        self.table.setColumnWidth(0, 230)
        self.table.setColumnWidth(2, 70)
        self.table.setColumnWidth(3, 80)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.setShowGrid(False)
        tlay.addWidget(self.table, 1)
        table_card.layout().setStretchFactor(self.table, 1)

        # stato vuoto sopra la tabella
        self.empty_lbl = QLabel("📂\n\nSeleziona una cartella e premi «Analizza cartella»\nper vedere l'anteprima delle operazioni.")
        self.empty_lbl.setAlignment(Qt.AlignCenter)
        self.empty_lbl.setObjectName("muted")
        self.empty_lbl.setStyleSheet("font-size: 14px; padding: 40px;")
        self.empty_lbl.setParent(self.table.viewport())
        self.empty_lbl.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.table.viewport().installEventFilter(self)

        # log collassabile (chiuso di default)
        log_card, llay = card_layout(right)
        lhead = QHBoxLayout()
        self.btn_log_toggle = btn("▸  Log", "ghost", self.toggle_log)
        self.btn_log_toggle.setStyleSheet("font-weight: 600; padding: 2px 4px;")
        lhead.addWidget(self.btn_log_toggle)
        lhead.addStretch(1)
        lhead.addWidget(btn("Log completo", "link", lambda: mw.show_page("log")))
        llay.addLayout(lhead)
        self.txt_log = QTextEdit()
        self.txt_log.setObjectName("log")
        self.txt_log.setReadOnly(True)
        self.txt_log.setFixedHeight(110)
        self.txt_log.setVisible(False)
        llay.addWidget(self.txt_log)
        llay.setContentsMargins(12, 6, 12, 8)

    # ---- helpers pagina ----
    def eventFilter(self, obj, evt):
        if obj is self.table.viewport() and evt.type() == QEvent.Resize:
            self._center_empty()
        return super().eventFilter(obj, evt)

    def _center_empty(self):
        vp = self.table.viewport()
        self.empty_lbl.setGeometry(vp.rect())

    def showEvent(self, evt):
        super().showEvent(evt)
        self._center_empty()

    def browse(self):
        d = QFileDialog.getExistingDirectory(self, "Seleziona cartella")
        if d:
            self.dir_edit.setText(d)

    def _set_all_rules(self, v):
        tab = self.rule_tabs.currentWidget()
        if isinstance(tab, RulesCheckTab):
            tab.set_all(v)

    def ripristina(self):
        r = QMessageBox.question(self, "Regole", "Ripristinare le regole predefinite?\nLe modifiche andranno perse.")
        if r == QMessageBox.Yes:
            self.mw.on_rules_saved(default_rules())
            self.mw.page_regole.editor.fill(default_rules())

    def rebuild_rule_tabs(self):
        self.rule_tabs.clear()
        r = self.mw.rules

        def nice(c):
            return c.split("/")[-1].lstrip("_").replace("_", " ")

        self.tab_file = RulesCheckTab([(c, nice(c)) for c in r["sem_file"]])
        self.tab_ext = RulesCheckTab([(c, nice(c)) for c in r["estensioni"]])
        self.tab_cart = RulesCheckTab([(c, nice(c)) for c in r["cartelle"]])
        self.rule_tabs.addTab(self.tab_file, "File")
        self.rule_tabs.addTab(self.tab_ext, "Estensioni")
        self.rule_tabs.addTab(self.tab_cart, "Cartelle")

    def reset_preview(self):
        self.table.setRowCount(0)
        self.empty_lbl.setVisible(True)
        self._center_empty()
        self.lbl_stats.setText("Analisi in corso…")

    def fill_table(self, ops, saltati, root):
        self.table.setRowCount(0)
        rows = ops + [{"source": Path(n), "dest": None, "categoria": "", "azione": "skip",
                       "motivo": f"SALTATO: {e}", "ext": "-", "size": 0, "is_dir": False}
                      for n, e in saltati]
        self.table.setRowCount(len(rows))
        for i, op in enumerate(rows):
            src = op["source"].name
            if op["dest"] is not None:
                rel = str(op["dest"].relative_to(root)) if str(op["dest"]).startswith(str(root)) else str(op["dest"])
            else:
                rel = "-"
            dim = f"{op['size']} file" if op["is_dir"] else (fmt_size(op["size"]) if op["size"] else "-")
            vals = [src, rel, op["ext"], dim, op["motivo"]]
            for j, v in enumerate(vals):
                item = QTableWidgetItem(v)
                if op["azione"] == "dup":
                    item.setForeground(QColor(AMBER))
                elif op["azione"] == "skip":
                    item.setForeground(QColor(RED))
                self.table.setItem(i, j, item)
        self.empty_lbl.setVisible(False)

    def set_stats(self, tot, dup, skip, size):
        self.lbl_stats.setText(f"{tot} operazioni   ·   {dup} duplicati   ·   {skip} saltati   ·   {size}")

    def toggle_log(self):
        vis = not self.txt_log.isVisible()
        self.txt_log.setVisible(vis)
        self.btn_log_toggle.setText("▾  Log" if vis else "▸  Log")

    def append_log(self, line):
        self.txt_log.append(line)

    def clear_log(self):
        self.txt_log.clear()


# ==============================================================================
# PAGINA REGOLE
# ==============================================================================
class RegolePage(QWidget):
    def __init__(self, mw):
        super().__init__()
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 14)
        root.setSpacing(8)
        h = QHBoxLayout()
        t = QLabel("Regole di organizzazione")
        t.setObjectName("h1")
        st = QLabel("Un rigo per regola — salvate in regole.json accanto alla app.")
        st.setObjectName("sub")
        h.addWidget(t)
        h.addWidget(st, 0, Qt.AlignBottom)
        h.addStretch(1)
        h.addWidget(btn("＋  Nuova regola guidata", "primary",
                        lambda: RuleWizardDialog(mw, self.editor).exec()))
        root.addLayout(h)

        f, lay = card_layout(root)
        root.layout().setStretchFactor(f, 1)
        self.editor = RulesEditorWidget(f, mw.rules, mw.on_rules_saved, mw)
        lay.addWidget(self.editor)


class RulesEditorWidget(QWidget):
    """Editor delle regole: vista strutturata a tabelle + vista testo avanzata."""

    HEADERS = {
        "sem_file": ["Categoria", "Regex (cercata nel nome del file)", ""],
        "estensioni": ["Categoria", "Estensioni (separate da virgola)", ""],
        "cartelle": ["Categoria", "Parole chiave (separate da virgola)", ""],
        "ext_map_cartelle": ["Estensione", "Categoria di destinazione", ""],
        "raggruppamenti": ["Categoria", "Regex di raggruppamento (gruppo di cattura)", ""],
    }

    def __init__(self, parent, rules, on_save, mw=None):
        super().__init__(parent)
        self.on_save = on_save
        self.mw = mw
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)

        self.kinds = ["sem_file", "estensioni", "cartelle", "ext_map_cartelle", "raggruppamenti"]
        titles = ["Regole file", "Estensioni file", "Parole chiave cartelle", "Estensioni cartelle", "Raggruppamenti"]

        # toggle vista
        toprow = QHBoxLayout()
        hint = QLabel("Modifica le celle con doppio clic. «Vista testo» per il formato grezzo.")
        hint.setObjectName("muted")
        toprow.addWidget(hint)
        toprow.addStretch(1)
        self.btn_view = btn("</>  Vista testo avanzata", "neutral", self._toggle_view)
        toprow.addWidget(self.btn_view)
        lay.addLayout(toprow)

        self.tabs = QTabWidget()
        self.stacks = {}
        self.tables = {}
        self.texts = {}
        for kind, tit in zip(self.kinds, titles):
            stack = QStackedWidget()
            self.stacks[kind] = stack

            # -- vista tabellare --
            tpage = QWidget()
            pl = QVBoxLayout(tpage)
            pl.setContentsMargins(2, 4, 2, 2)
            pl.setSpacing(4)
            tb = QTableWidget(0, 3)
            tb.setHorizontalHeaderLabels(self.HEADERS[kind])
            tb.horizontalHeader().setSectionResizeMode(0, QHeaderView.Interactive)
            tb.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
            tb.setColumnWidth(0, 210)
            tb.setColumnWidth(2, 70)
            tb.verticalHeader().setVisible(False)
            tb.setAlternatingRowColors(True)
            tb.setShowGrid(False)
            self.tables[kind] = tb
            pl.addWidget(tb, 1)
            rowb = QHBoxLayout()
            rowb.addWidget(btn("＋  Aggiungi riga vuota", "ghost",
                               lambda _=False, k=kind: self._add_row(k)))
            rowb.addStretch(1)
            pl.addLayout(rowb)
            stack.addWidget(tpage)

            # -- vista testo --
            txt = QPlainTextEdit()
            txt.setObjectName("rules")
            self.texts[kind] = txt
            stack.addWidget(txt)

            self.tabs.addTab(stack, tit)
        lay.addWidget(self.tabs, 1)

        bar = QHBoxLayout()
        bar.addWidget(btn("Salva e applica", "primary", self._save))
        bar.addWidget(btn("Carica da file…", "neutral", self._load_file))
        bar.addWidget(btn("Ripristina default", "neutral", lambda: self.fill(default_rules())))
        bar.addStretch(1)
        lay.addLayout(bar)
        self.fill(rules)

    # ---------------- modello <-> viste ----------------
    def _add_row(self, kind, key="", val=""):
        tb = self.tables[kind]
        r = tb.rowCount()
        tb.insertRow(r)
        ik, iv = QTableWidgetItem(key), QTableWidgetItem(val)
        ik.setToolTip(key)
        iv.setToolTip(val)
        tb.setItem(r, 0, ik)
        tb.setItem(r, 1, iv)
        actw = QWidget()
        al = QHBoxLayout(actw)
        al.setContentsMargins(2, 0, 2, 0)
        al.setSpacing(0)
        ic_edit = QIcon(str(asset_path("edit.png")))
        ic_del = QIcon(str(asset_path("del.png")))
        editb = btn("", "ghost")
        editb.setIcon(ic_edit)
        editb.setIconSize(QSize(15, 15))
        editb.setFixedWidth(30)
        editb.setToolTip("Modifica nel wizard guidato")
        editb.clicked.connect(lambda *a, b=editb: self._edit_row(tb, b))
        delb = btn("", "ghost")
        delb.setIcon(ic_del)
        delb.setIconSize(QSize(15, 15))
        delb.setFixedWidth(30)
        delb.setToolTip("Elimina riga")
        delb.clicked.connect(lambda *a, b=delb: self._del_row(tb, b))
        al.addWidget(editb)
        al.addWidget(delb)
        tb.setCellWidget(r, 2, actw)
        if not key:
            tb.editItem(tb.item(r, 0))

    def _del_row(self, tb, delb):
        kind = self._kind_of_table(tb)
        for r in range(tb.rowCount()):
            cell = tb.cellWidget(r, 2)
            if cell is not None and delb in cell.findChildren(QPushButton):
                tb.removeRow(r)
                self._sync_texts_from_tables()
                return

    def _kind_of_table(self, tb):
        for k, t in self.tables.items():
            if t is tb:
                return k
        return self.kinds[0]

    def _edit_row(self, tb, editb):
        kind = self._kind_of_table(tb)
        for r in range(tb.rowCount()):
            cell = tb.cellWidget(r, 2)
            if cell is not None and editb in cell.findChildren(QPushButton):
                key = tb.item(r, 0).text() if tb.item(r, 0) else ""
                val = tb.item(r, 1).text() if tb.item(r, 1) else ""
                parent = self.mw if self.mw is not None else self.window()
                RuleWizardDialog(parent, self, edit=(kind, r, key, val)).exec()
                return

    def update_rule(self, kind, row, key, val):
        """Usata dal wizard in modalita' modifica."""
        tb = self.tables[kind]
        if 0 <= row < tb.rowCount():
            ik, iv = QTableWidgetItem(key), QTableWidgetItem(val)
            ik.setToolTip(key)
            iv.setToolTip(val)
            tb.setItem(row, 0, ik)
            tb.setItem(row, 1, iv)
        self._sync_texts_from_tables()
        self.tabs.setCurrentIndex(self.kinds.index(kind))

    def _sync_texts_from_tables(self):
        rules = self._rules_from_rows(self._model_from_tables())
        self._fill_texts(rules)

    def _model_from_tables(self):
        model = {}
        for kind in self.kinds:
            tb = self.tables[kind]
            rows = []
            for r in range(tb.rowCount()):
                k = (tb.item(r, 0).text() if tb.item(r, 0) else "").strip()
                v = (tb.item(r, 1).text() if tb.item(r, 1) else "").strip()
                if k or v:
                    rows.append([k, v])
            model[kind] = rows
        return model

    def _fill_tables(self, rules):
        for kind in self.kinds:
            tb = self.tables[kind]
            tb.setRowCount(0)
            for key, val in rules[kind].items():
                if isinstance(val, list):
                    val = ", ".join(val)
                self._add_row(kind, key, val)

    def _fill_texts(self, rules):
        for kind in self.kinds:
            self.texts[kind].setPlainText(HELP_EDITOR[kind] + "\n" + self._dump(kind, rules))

    @staticmethod
    def _dump(kind, rules) -> str:
        lines = []
        for cat, val in rules[kind].items():
            if isinstance(val, list):
                lines.append(f"{cat} ::: {', '.join(val)}")
            else:
                lines.append(f"{cat} ::: {val}")
        return "\n".join(lines)

    def fill(self, rules):
        self._fill_tables(rules)
        self._fill_texts(rules)

    def insert_rule(self, kind, key, val):
        """Usata dal wizard: aggiunge una regola e mostra la scheda giusta."""
        self._add_row(kind, key, val)
        self._sync_texts_from_tables()
        self.tabs.setCurrentIndex(self.kinds.index(kind))

    # ---------------- conversione/validazione ----------------
    @staticmethod
    def _rules_from_rows(model):
        rules = {}
        for kind, rows in model.items():
            out = {}
            for k, v in rows:
                if kind in ("estensioni", "cartelle"):
                    vals = [x.strip() for x in v.split(",") if x.strip()]
                    if kind == "estensioni":
                        vals = [x.lower() if x.startswith(".") else "." + x.lower() for x in vals]
                    out[k] = vals
                else:
                    if kind == "ext_map_cartelle":
                        k = k.lower() if k.startswith(".") else "." + k.lower()
                    out[k] = v
            rules[kind] = out
        return rules

    @staticmethod
    def _parse(txt, kind):
        out_rows = []
        for i, line in enumerate(txt.splitlines(), 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if ":::" not in line:
                raise ValueError(f"Riga {i}: manca il separatore ':::'  ->  {line}")
            cat, _, val = line.partition(":::")
            cat, val = cat.strip(), val.strip()
            if not cat or not val:
                raise ValueError(f"Riga {i}: categoria o valore vuoti  ->  {line}")
            out_rows.append([cat, val])
        return out_rows

    def _in_text_mode(self):
        return self.stacks[self.kinds[0]].currentIndex() == 1

    def _sync_model(self):
        """Ritorna il modello righe dalla vista attiva. Solleva ValueError se testo invalido."""
        if self._in_text_mode():
            model = {}
            for kind in self.kinds:
                model[kind] = self._parse(self.texts[kind].toPlainText(), kind)
            return model
        return self._model_from_tables()

    def _validate_rules(self, rules):
        for kind in self.kinds:
            for k, v in rules[kind].items():
                if not k or (not v and not isinstance(v, list)) or (isinstance(v, list) and not v):
                    raise ValueError(f"Voce incompleta in '{kind}': controlla categoria e valori.")
        for kind in ("sem_file", "raggruppamenti"):
            for cat, pat in rules[kind].items():
                try:
                    re.compile(pat)
                except re.error as ex:
                    raise ValueError(f"Regex non valida in '{cat}' ({kind}):\n{ex}")

    def _toggle_view(self):
        going_text = not self._in_text_mode()
        if going_text:
            # aggiorna i testi dalle tabelle prima di mostrarli
            rules = self._rules_from_rows(self._model_from_tables())
            self._fill_texts(rules)
        else:
            try:
                model = self._sync_model()
            except ValueError as ex:
                QMessageBox.critical(self, "Errore nel testo", str(ex))
                return
            rules = self._rules_from_rows(model)
            self._fill_tables(rules)
        for kind in self.kinds:
            self.stacks[kind].setCurrentIndex(1 if going_text else 0)
        self.btn_view.setText("▦  Vista guidata" if going_text else "</>  Vista testo avanzata")

    def _save(self):
        try:
            model = self._sync_model()
            rules = self._rules_from_rows(model)
            self._validate_rules(rules)
        except ValueError as ex:
            QMessageBox.critical(self, "Errore nelle regole", str(ex))
            return
        # riallinea entrambe le viste
        self._fill_tables(rules)
        self._fill_texts(rules)
        self.on_save(rules)
        QMessageBox.information(self, "Regole", "Regole salvate e applicate.")

    def _load_file(self):
        p, _ = QFileDialog.getOpenFileName(self, "Apri file regole", "",
                                           "File regole (*.json);;Tutti i file (*)")
        if not p:
            return
        try:
            rules = carica_regole(Path(p))
            compila_regole(rules)
        except Exception as ex:
            QMessageBox.critical(self, "Errore", f"File regole non valido:\n{ex}")
            return
        self.fill(rules)


HELP_EDITOR = {
    "sem_file": (
        "# Un rigo per regola:  CATEGORIA ::: ESPRESSIONE_REGOLARE\n"
        "# Le regole sono valutate dall'alto verso il basso sul NOME del file.\n"
        "# Le categorie possono contenere sottocartelle, es: _Lavoro_Charter/Documenti\n"
    ),
    "estensioni": (
        "# Un rigo per categoria:  CATEGORIA ::: .est1, .est2, .est3\n"
        "# Usata se nessuna regola semantica corrisponde.\n"
    ),
    "cartelle": (
        "# Un rigo per categoria:  CATEGORIA ::: parola1, parola2, frase intera\n"
        "# Parole chiave cercate nel nome della cartella e dei file contenuti.\n"
    ),
    "ext_map_cartelle": (
        "# Fallback cartelle:  .estensione ::: CATEGORIA\n"
        "# Se una cartella non corrisponde a parole chiave, viene classificata\n"
        "# in base all'estensione prevalente dei file contenuti.\n"
    ),
    "raggruppamenti": (
        "# Raggruppamento dinamico:  CATEGORIA ::: REGEX_CON_GRUPPO_DI_CATTURA\n"
        "# Se il nome file corrisponde, il valore catturato dal primo gruppo ( )\n"
        "# diventa una sottocartella della categoria (prima dell'eventuale anno).\n"
        "# Esempio: _Lavoro_Progetti ::: cliente[\\s_-]?([a-z0-9]+)\n"
        "#   'proposta_cliente_acme.docx' finisce in _Lavoro_Progetti/acme/\n"
    ),
}


# ==============================================================================
# PAGINA IMPOSTAZIONI
# ==============================================================================
class ImpostazioniPage(QWidget):
    def __init__(self, mw):
        super().__init__()
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 14)
        root.setSpacing(8)
        t = QLabel("Impostazioni")
        t.setObjectName("h1")
        root.addWidget(t)

        f, lay = card_layout(root)
        s = QLabel("File delle regole")
        s.setObjectName("section")
        lay.addWidget(s)
        lp = QLabel(f"Percorso: {rules_file_path()}")
        lp.setObjectName("muted")
        lp.setWordWrap(True)
        lay.addWidget(lp)
        row = QHBoxLayout()
        row.addWidget(btn("Carica regole da file…", "neutral", lambda: self._carica(mw)))
        row.addWidget(btn("Ripristina predefinite", "neutral",
                          lambda: mw.on_rules_saved(default_rules())))
        row.addStretch(1)
        lay.addLayout(row)

        f2, lay2 = card_layout(root)
        s2 = QLabel("Opzioni predefinite")
        s2.setObjectName("section")
        lay2.addWidget(s2)
        lay2.addWidget(QLabel("Le opzioni (anno, duplicati) si configurano nella pagina Organizza."))
        root.addStretch(1)

    def _carica(self, mw):
        p, _ = QFileDialog.getOpenFileName(self, "Apri file regole", "",
                                           "File regole (*.json);;Tutti i file (*)")
        if not p:
            return
        try:
            rules = carica_regole(Path(p))
            compila_regole(rules)
        except Exception as ex:
            QMessageBox.critical(self, "Errore", f"File regole non valido:\n{ex}")
            return
        mw.on_rules_saved(rules)
        mw.page_regole.editor.fill(rules)


# ==============================================================================
# PAGINA LOG
# ==============================================================================
class LogPage(QWidget):
    def __init__(self, mw):
        super().__init__()
        self.mw = mw
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 14)
        root.setSpacing(8)
        h = QHBoxLayout()
        t = QLabel("Log e attività")
        t.setObjectName("h1")
        h.addWidget(t)
        h.addStretch(1)
        h.addWidget(btn("Apri file di log", "neutral", mw.open_log_file))
        h.addWidget(btn("Pulisci log", "neutral", mw.log_clear))
        root.addLayout(h)
        self.txt = QTextEdit()
        self.txt.setObjectName("log")
        self.txt.setReadOnly(True)
        root.addWidget(self.txt, 1)

    def append_log(self, line):
        self.txt.append(line)

    def clear_log(self):
        self.txt.clear()

    def get_log(self):
        return self.txt.toPlainText()


# ==============================================================================
# PAGINA AIUTO
# ==============================================================================
class AiutoPage(QWidget):
    def __init__(self, mw):
        super().__init__()
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 14)
        root.setSpacing(8)
        t = QLabel("Aiuto")
        t.setObjectName("h1")
        root.addWidget(t)
        f, lay = card_layout(root)
        testo = QLabel(carica_testo_aiuto())
        testo.setWordWrap(True)
        testo.setTextFormat(Qt.RichText)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        inner = QWidget()
        ilay = QVBoxLayout(inner)
        ilay.setContentsMargins(0, 0, 0, 0)
        ilay.addWidget(testo)
        ilay.addStretch(1)
        scroll.setWidget(inner)
        lay.addWidget(scroll, 1)
        root.layout().setStretchFactor(f, 1)


# ==============================================================================
# REPORT DIALOG
# ==============================================================================
class ReportDialog(QDialog):
    def __init__(self, mw, testo):
        super().__init__(mw)
        self.mw = mw
        self.testo = testo
        self.setWindowTitle("Report per IA")
        self.resize(1080, 660)
        self.setMinimumSize(900, 520)

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 12, 16, 12)
        root.setSpacing(8)
        h = QHBoxLayout()
        t = QLabel("Report per intelligenza artificiale")
        t.setObjectName("h1")
        st = QLabel("1. Copia il report → 2. Incollalo in un'IA → 3. Incolla qui la risposta JSON")
        st.setObjectName("sub")
        h.addWidget(t)
        h.addWidget(st, 0, Qt.AlignBottom)
        h.addStretch(1)
        root.addLayout(h)

        body = QHBoxLayout()
        body.setSpacing(10)
        root.addLayout(body, 1)

        # sinistra: report
        fl = QFrame()
        fl.setObjectName("card")
        ll = QVBoxLayout(fl)
        ll.setContentsMargins(12, 8, 12, 10)
        hh = QHBoxLayout()
        tt = QLabel("📄  Report da copiare")
        tt.setObjectName("section")
        hh.addWidget(tt)
        hh.addStretch(1)
        hh.addWidget(btn("💾  Salva…", "neutral", self._salva))
        hh.addWidget(btn("📋  Copia", "primary", self._copia))
        ll.addLayout(hh)
        txt = QPlainTextEdit()
        txt.setObjectName("rules")
        txt.setReadOnly(True)
        txt.setPlainText(testo)
        ll.addWidget(txt, 1)
        body.addWidget(fl, 1)

        # destra: importazione
        fr = QFrame()
        fr.setObjectName("card")
        lr = QVBoxLayout(fr)
        lr.setContentsMargins(12, 8, 12, 10)
        hr = QHBoxLayout()
        tr = QLabel("📥  Regole generate dall'IA")
        tr.setObjectName("section")
        hr.addWidget(tr)
        hr.addStretch(1)
        hr.addWidget(btn("📋  Incolla", "primary", self._incolla))
        hr.addWidget(btn("📂  Carica file…", "neutral", self._carica_file))
        hr.addWidget(btn("✔  Applica e salva", "success", self._applica))
        lr.addLayout(hr)
        note = QLabel("Incolla il JSON restituito dall'IA — anche con testo o markdown intorno, "
                      "il blocco verrà estratto.")
        note.setObjectName("muted")
        note.setWordWrap(True)
        lr.addWidget(note)
        self.txt_import = QPlainTextEdit()
        self.txt_import.setObjectName("rules")
        self.txt_import.setPlaceholderText('{"sem_file": {...}, "estensioni": {...}, ...}')
        lr.addWidget(self.txt_import, 1)
        self.lbl_esito = QLabel("")
        self.lbl_esito.setWordWrap(True)
        lr.addWidget(self.lbl_esito)
        body.addWidget(fr, 1)

        bar = QHBoxLayout()
        bar.addStretch(1)
        bar.addWidget(btn("Chiudi", "neutral", self.accept))
        root.addLayout(bar)

    def _copia(self):
        QApplication.clipboard().setText(self.testo)
        QMessageBox.information(self, "Report", "Report copiato negli appunti.")

    def _salva(self):
        p, _ = QFileDialog.getSaveFileName(self, "Salva report", "report_per_IA.txt",
                                           "File di testo (*.txt);;Tutti i file (*)")
        if p:
            Path(p).write_text(self.testo, encoding="utf-8")

    def _incolla(self):
        testo = QApplication.clipboard().text()
        if not testo.strip():
            self._feedback("✖  Negli appunti non c'è testo da incollare.", RED)
            return
        self.txt_import.setPlainText(testo)
        self._feedback("Testo incollato dagli appunti — verifica e premi «Applica e salva».", MUTED)

    def _carica_file(self):
        p, _ = QFileDialog.getOpenFileName(self, "Apri file regole", "",
                                           "File regole (*.json *.txt);;Tutti i file (*)")
        if not p:
            return
        try:
            contenuto = Path(p).read_text(encoding="utf-8")
        except OSError as ex:
            QMessageBox.critical(self, "Errore", f"Impossibile leggere il file:\n{ex}")
            return
        self.txt_import.setPlainText(contenuto)
        self._feedback(f"Caricato {Path(p).name} — verifica e premi «Applica e salva».", MUTED)

    @staticmethod
    def _estrai_json(testo):
        testo = testo.strip()
        m = re.search(r"```(?:json)?\s*(.*?)```", testo, re.DOTALL)
        if m:
            testo = m.group(1).strip()
        start = testo.find("{")
        if start >= 0:
            depth, end = 0, -1
            for i, ch in enumerate(testo[start:], start):
                if ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0:
                        end = i
                        break
            if end > start:
                return testo[start:end + 1]
        return testo

    def _feedback(self, msg, color):
        self.lbl_esito.setText(msg)
        self.lbl_esito.setStyleSheet(f"color: {color};")

    def _applica(self):
        import json
        grezzo = self.txt_import.toPlainText().strip()
        if not grezzo:
            self._feedback("✖  Incolla prima il JSON delle regole.", RED)
            return
        try:
            data = json.loads(self._estrai_json(grezzo))
            if not isinstance(data, dict):
                raise ValueError("Il JSON non e' un oggetto.")
            # formato nuovo: {"manutenzione": {...}, "regole": {...}} — vecchio: regole al top level
            grezzo_regole = data.get("regole") if isinstance(data.get("regole"), dict) else data
            if not any(k in grezzo_regole for k in ("sem_file", "estensioni", "cartelle", "ext_map_cartelle")):
                raise ValueError("Il JSON non contiene nessuna sezione di regole "
                                 "(sem_file, estensioni, cartelle, ext_map_cartelle).")
            manut = data.get("manutenzione") if isinstance(data.get("manutenzione"), dict) else None
            rules = default_rules()
            for key in rules:
                if key in grezzo_regole:
                    if not isinstance(grezzo_regole[key], dict):
                        raise ValueError(f"'{key}' deve essere un oggetto/dizionario.")
                    rules[key] = grezzo_regole[key]
            compila_regole(rules)
        except json.JSONDecodeError as ex:
            self._feedback(f"✖  JSON non valido: {ex}", RED)
            return
        except (ValueError, re.error) as ex:
            self._feedback(f"✖  {ex}", RED)
            return

        n = sum(len(rules[k]) for k in ("sem_file", "estensioni", "cartelle"))
        r = QMessageBox.question(
            self, "Applicare le regole?",
            f"Verranno applicate {n} regole/categorie e salvate in regole.json,\n"
            "sostituendo le regole correnti. Continuare?")
        if r != QMessageBox.Yes:
            return
        self.mw.on_rules_saved(rules)
        self.mw.page_regole.editor.fill(rules)
        self._feedback(f"✔  {n} regole applicate e salvate in regole.json.", GREEN)

        # sezione manutenzione: anteprima dry-run con azioni consigliate
        if manut and any(manut.get(k) for k in
                         ("accorpa_cartelle", "rielabora_cartelle", "elimina_vuote", "pulizia_temporanei")):
            ManutenzioneDialog(self.mw, manut, parent=self).exec()


# ==============================================================================
# DIALOG MANUTENZIONE CONSIGLIATA IA — anteprima dry-run + esecuzione selettiva
# ==============================================================================
class ManutenzioneDialog(QDialog):
    """Mostra le direttive di manutenzione dell'IA con anteprima (dry-run),
    checkbox gia' spuntate e pulsante di esecuzione."""

    def __init__(self, mw, manut, parent=None):
        super().__init__(parent or mw)
        self.mw = mw
        self.manut = manut
        self.setWindowTitle("Manutenzione consigliata dall'IA")
        self.setMinimumWidth(620)
        self.setMinimumHeight(420)

        root = Path(mw.page_organizza.dir_edit.text().strip().strip('"'))
        opts = mw.get_opts()
        self.root, self.opts = root, opts
        self.voci = piano_manutenzione(root, manut, opts) if root.is_dir() else []
        self.boxes = {}

        lay = QVBoxLayout(self)
        t = QLabel("Manutenzione consigliata")
        t.setObjectName("title")
        lay.addWidget(t)
        sub = QLabel("Anteprima delle azioni proposte — niente è ancora stato toccato. "
                     "Deseleziona ciò che non vuoi, poi esegui.")
        sub.setObjectName("muted")
        sub.setWordWrap(True)
        lay.addWidget(sub)

        if not root.is_dir():
            err = QLabel("La cartella selezionata nella schermata principale non è valida.")
            err.setStyleSheet(f"color: {RED};")
            lay.addWidget(err)
        elif not self.voci:
            lay.addWidget(QLabel("Nessuna azione di manutenzione proposta."))
        else:
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setFrameShape(QFrame.NoFrame)
            inner = QWidget()
            vb = QVBoxLayout(inner)
            vb.setSpacing(6)
            for voce in self.voci:
                cb = QCheckBox(voce["titolo"])
                cb.setChecked(voce["attiva"])
                cb.setEnabled(voce["attiva"])
                vb.addWidget(cb)
                self.boxes[voce["chiave"]] = cb
                det = QLabel(voce["dettaglio"])
                det.setObjectName("muted")
                det.setWordWrap(True)
                det.setContentsMargins(24, 0, 0, 0)
                vb.addWidget(det)
                if voce["motivo"]:
                    mot = QLabel(f"Perché: {voce['motivo']}")
                    mot.setWordWrap(True)
                    mot.setContentsMargins(24, 0, 0, 0)
                    mot.setStyleSheet(f"color: {BLUE}; font-size: 11px; font-style: italic;")
                    vb.addWidget(mot)
            vb.addStretch(1)
            scroll.setWidget(inner)
            lay.addWidget(scroll, 1)

        self.lbl_esito = QLabel("")
        self.lbl_esito.setWordWrap(True)
        lay.addWidget(self.lbl_esito)

        bar = QHBoxLayout()
        self.btn_esegui = btn("▶  Esegui manutenzione consigliata", "primary", self._esegui)
        self.btn_esegui.setEnabled(bool(self.voci) and root.is_dir())
        bar.addWidget(self.btn_esegui)
        bar.addStretch(1)
        bar.addWidget(btn("Chiudi", "neutral", self.accept))
        lay.addLayout(bar)

    def _esegui(self):
        selezioni = {k for k, cb in self.boxes.items() if cb.isChecked() and cb.isEnabled()}
        if not selezioni:
            self.lbl_esito.setText("Nessuna azione selezionata.")
            self.lbl_esito.setStyleSheet(f"color: {MUTED};")
            return
        n_sel = len(selezioni)
        r = QMessageBox.question(
            self, "Eseguire la manutenzione?",
            f"Verranno eseguite {n_sel} azioni su «{self.root}».\n"
            "I file eliminati finiscono nel Cestino (recuperabili). Continuare?")
        if r != QMessageBox.Yes:
            return
        self.btn_esegui.setEnabled(False)
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            log_cb = self.mw.log
            out = esegui_manutenzione(self.root, self.manut, selezioni, self.opts, log_cb)
        finally:
            QApplication.restoreOverrideCursor()
        parti = []
        if out["accorpati"]:
            parti.append(f"{out['accorpati']} file accorpati")
        if out["rielaborati"]:
            parti.append(f"{out['rielaborati']} file rismistati")
        if out["eliminate"]:
            parti.append(f"{out['eliminate']} cartelle vuote eliminate")
        if out["cestinati"]:
            parti.append(f"{out['cestinati']} file nel cestino")
        if out["errori"]:
            parti.append(f"{len(out['errori'])} errori (vedi log)")
        msg = ", ".join(parti) or "nessuna modifica necessaria"
        self.lbl_esito.setText(f"✔  Manutenzione completata: {msg}.")
        self.lbl_esito.setStyleSheet(f"color: {GREEN};")
        self.mw.log(f"Manutenzione IA completata: {msg}")
        QMessageBox.information(self, "Manutenzione", f"Completata: {msg}.\n"
                                "Puoi rieseguire l'analisi per vedere il risultato.")
        self.accept()


# ==============================================================================
# WIZARD NUOVA REGOLA GUIDATA
# ==============================================================================
def normalizza_categoria(nome: str) -> str:
    """Normalizza il nome categoria: '_' iniziale, spazi -> '_', supporto sottocartelle '/'."""
    parti = []
    for p in nome.strip().split("/"):
        p = p.strip().replace(" ", "_")
        if not p:
            continue
        parti.append(p if p.startswith("_") else "_" + p)
    return "/".join(parti)


def _classe_ok(content: str) -> bool:
    """Una classe [xyz] e' rappresentabile in modalita' semplice se e' un elenco
    puro di caratteri/intervalli: niente escape, niente negazione, non vuota."""
    return bool(content) and "\\" not in content and not content.startswith("^")


def kw_to_regex(kw: str) -> str:
    """Converte una parola chiave della modalita' semplice in frammento regex.
    Sintassi: * = qualsiasi testo, # = una cifra, [ae] = una lettera tra quelle,
    [0-9] = intervallo, (a|e) = varianti, spazio/-/_ = separatori equivalenti."""
    out = []
    i = 0
    while i < len(kw):
        c = kw[i]
        if c in " \t_-":
            while i < len(kw) and kw[i] in " \t_-":
                i += 1
            out.append(r"[\s_-]?")
        elif c == "*":
            out.append(".*")
            i += 1
        elif c == "#":
            out.append(r"\d")
            i += 1
        elif c == "[":
            j = kw.find("]", i + 1)
            if j == -1:
                out.append(re.escape(c))
                i += 1
                continue
            content = kw[i + 1:j]
            if _classe_ok(content):
                out.append("[" + content + "]")
            else:
                out.append(re.escape("[" + content + "]"))
            i = j + 1
        elif c == "(":
            j = kw.find(")", i + 1)
            if j == -1:
                out.append(re.escape(c))
                i += 1
                continue
            alts = kw[i + 1:j].split("|")
            g = "(?:" + "|".join(re.escape(a) for a in alts) + ")"
            i = j + 1
            if i < len(kw) and kw[i] == "?":  # (x)? = elemento opzionale
                g += "?"
                i += 1
            out.append(g)
        else:
            out.append(re.escape(c))
            i += 1
    return "".join(out)


def genera_regex_semplice(keywords) -> str:
    """Genera una regex nel formato standard dai elenchi di parole chiave."""
    parti = []
    for kw in keywords:
        kw = kw.strip().lower()
        if not kw:
            continue
        r = kw_to_regex(kw)
        if r:
            parti.append(r)
    if not parti:
        return ""
    return r"(?:^|[^a-z0-9])(" + "|".join(parti) + r")(?:[^a-z0-9]|$)"


def _split_top_level(s: str):
    """Divide sulle | di primo livello, rispettando gruppi e escape."""
    parts, cur, depth, i = [], "", 0, 0
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s):
            cur += s[i:i + 2]
            i += 2
            continue
        if c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
        if c == "|" and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += c
        i += 1
    parts.append(cur)
    return parts


def regex_to_kw(part: str):
    """Inverso di kw_to_regex per un singolo frammento. None se non rappresentabile."""
    METACAR = "*+?^$|(){}."
    out = ""
    i = 0
    while i < len(part):
        if part.startswith(r"[\s_-]", i):
            out += " "
            i += 6
            if i < len(part) and part[i] == "?":
                i += 1  # separatore opzionale delle regex scritte a mano
        elif part.startswith(".*", i):
            out += "*"
            i += 2
        elif part.startswith(r"\d", i):
            i += 2
            mrep = re.match(r"\{(\d+)\}", part[i:])
            nrep = int(mrep.group(1)) if mrep else 1
            if mrep:
                i += mrep.end()
            out += "#" * nrep
        elif part.startswith("(?:", i):
            depth, j = 1, i + 3
            while j < len(part) and depth:
                if part[j] == "(":
                    depth += 1
                elif part[j] == ")":
                    depth -= 1
                j += 1
            if depth:
                return None
            inner = part[i + 3:j - 1]
            alts = _split_top_level(inner)
            simple = []
            for a in alts:
                if not re.fullmatch(r"(?:\\.|[^*#\[\](){}+?^$|])*", a):
                    return None
                simple.append(re.sub(r"\\(.)", r"\1", a))
            opt = j < len(part) and part[j] == "?"
            if opt:
                j += 1
            out += "(" + "|".join(simple) + ")" + ("?" if opt else "")
            i = j
        elif part[i] == "[":
            j = part.find("]", i + 1)
            if j == -1 or not _classe_ok(part[i + 1:j]):
                return None
            out += "[" + part[i + 1:j] + "]"
            i = j + 1
        elif part[i] == "\\" and i + 1 < len(part):
            out += part[i + 1]
            i += 2
        elif part[i] in METACAR or part[i] == "]":
            return None  # quantificatore/metacarattere non rappresentabile
        else:
            c = part[i]
            # carattere opzionale x? -> (x)?
            if i + 1 < len(part) and part[i + 1] == "?":
                out += "(" + c + ")?"
                i += 2
            else:
                out += c
                i += 1
    return out


def keywords_da_regex(rx: str):
    """Tenta l'inverso di genera_regex_semplice: estrae le parole chiave da una regex
    nel formato generato. Ritorna la lista di keyword oppure None se non convertibile."""
    m = re.fullmatch(r"\(\?:\^\|\[\^a-z0-9\]\)\((.*)\)\(\?:\[\^a-z0-9\]\|\$\)", rx.strip(), re.DOTALL)
    if not m:
        return None
    parti = _split_top_level(m.group(1))
    kws = []
    for p in parti:
        if not p:
            return None
        kw = regex_to_kw(p)
        if kw is None or not kw.strip():
            return None
        kws.append(kw.strip())
    return kws


class RuleWizardDialog(QDialog):
    """Inserimento guidato di una nuova regola, con test live su nomi di esempio."""

    TIPI = [
        ("sem_file", "Regole file (nome file)", "Categorie riconosciute dal nome del file tramite regex."),
        ("estensioni", "Estensioni file", "Classificazione per tipo di file (fallback)."),
        ("cartelle", "Parole chiave cartelle", "Per classificare intere sottocartelle."),
        ("ext_map_cartelle", "Estensione cartella (fallback)", "Cartella classificata in base all'estensione prevalente dei file contenuti."),
        ("raggruppamenti", "Raggruppamento dinamico", "Sottocartella automatica dal nome file (cliente, fornitore, pratica...) tramite gruppo di cattura."),
    ]

    def __init__(self, mw, editor, edit=None):
        super().__init__(mw)
        self.mw = mw
        self.editor = editor
        self.edit = edit  # tupla (kind, row, key, val) in modalita' modifica
        self.setWindowTitle("Modifica regola" if edit else "Nuova regola guidata")
        self.setMinimumWidth(560)

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(8)

        # tipo regola
        lt = QLabel("Tipo di regola")
        lt.setObjectName("section")
        root.addWidget(lt)
        self.radios = {}
        row_t = QHBoxLayout()
        for i, (kind, label, hint) in enumerate(self.TIPI):
            rb = QRadioButton(label)
            rb.setToolTip(hint)
            if i == 0:
                rb.setChecked(True)
            rb.toggled.connect(self._refresh)
            self.radios[kind] = rb
            row_t.addWidget(rb)
        row_t.addStretch(1)
        root.addLayout(row_t)

        # categoria
        rowc = QHBoxLayout()
        rowc.addWidget(QLabel("Categoria di destinazione"))
        self.ed_cat = QLineEdit()
        self.ed_cat.setPlaceholderText("es. Fatture oppure _Lavoro/Fatture")
        self.ed_cat.textChanged.connect(self._refresh)
        rowc.addWidget(self.ed_cat, 1)
        self.lbl_cat_norm = QLabel("")
        self.lbl_cat_norm.setObjectName("muted")
        rowc.addWidget(self.lbl_cat_norm)
        root.addLayout(rowc)

        # modalita' regex (solo sem_file)
        self.box_mode = QWidget()
        ml = QHBoxLayout(self.box_mode)
        ml.setContentsMargins(0, 0, 0, 0)
        self.rb_semplice = QRadioButton("Semplice: parole chiave (virgola)")
        self.rb_semplice.setChecked(True)
        self.rb_avanzata = QRadioButton("Avanzata: regex manuale")
        self.rb_semplice.toggled.connect(self._mode_changed)
        self.rb_avanzata.toggled.connect(self._mode_changed)
        self._mode_guard = False
        ml.addWidget(self.rb_semplice)
        ml.addWidget(self.rb_avanzata)
        ml.addStretch(1)
        root.addWidget(self.box_mode)

        # valori
        self.lbl_val = QLabel("Parole chiave")
        root.addWidget(self.lbl_val)
        self.ed_val = QLineEdit()
        self.ed_val.textChanged.connect(self._refresh)
        root.addWidget(self.ed_val)
        self.lbl_regex_preview = QLabel("")
        self.lbl_regex_preview.setObjectName("muted")
        self.lbl_regex_preview.setWordWrap(True)
        self.lbl_regex_preview.setStyleSheet("font-family: Consolas; font-size: 11px;")
        root.addWidget(self.lbl_regex_preview)
        self.lbl_legenda = QLabel(
            "<b>Legenda</b>: &nbsp;<code>spazio</code> <code>-</code> <code>_</code> separatori equivalenti"
            " &nbsp;\u00b7&nbsp; <code>*</code> qualsiasi testo &nbsp;\u00b7&nbsp; <code>#</code> una cifra"
            " &nbsp;\u00b7&nbsp; <code>[ae]</code> una lettera fra quelle &nbsp;\u00b7&nbsp;"
            " <code>[0-9]</code> intervallo &nbsp;\u00b7&nbsp; <code>(a|e)</code> varianti"
            " &nbsp;\u00b7&nbsp; <code>(x)?</code> opzionale")
        self.lbl_legenda.setObjectName("muted")
        self.lbl_legenda.setWordWrap(True)
        self.lbl_legenda.setStyleSheet("font-size: 11px;")
        root.addWidget(self.lbl_legenda)

        # test live
        lt2 = QLabel("Prova la regola — scrivi nomi di file/cartelle di esempio (uno per riga)")
        lt2.setObjectName("section")
        root.addWidget(lt2)
        self.ed_test = QPlainTextEdit()
        self.ed_test.setObjectName("rules")
        self.ed_test.setFixedHeight(80)
        self.ed_test.setPlaceholderText("fattura_enel_marzo.pdf\nfoto_vacanza.jpg\ncontratto affitto.pdf")
        self.ed_test.textChanged.connect(self._refresh)
        root.addWidget(self.ed_test)
        self.lbl_test_out = QLabel("")
        self.lbl_test_out.setWordWrap(True)
        self.lbl_test_out.setStyleSheet("font-family: Consolas; font-size: 11px;")
        self.lbl_test_out.setTextFormat(Qt.RichText)
        root.addWidget(self.lbl_test_out)

        # bottoni
        bar = QHBoxLayout()
        self.btn_insert = btn("✔  Inserisci regola", "success", self._insert)
        bar.addWidget(self.btn_insert)
        bar.addStretch(1)
        bar.addWidget(btn("Annulla", "neutral", self.reject))
        root.addLayout(bar)

        if edit:
            kind_e, row_e, key_e, val_e = edit
            self._mode_guard = True  # niente conversioni durante il prefill
            self.radios[kind_e].setChecked(True)
            for rb in self.radios.values():
                rb.setEnabled(False)  # in modifica il tipo resta quello originale
            if kind_e == "ext_map_cartelle":
                self.ed_cat.setText(val_e)
                self.ed_val.setText(key_e)
            else:
                self.ed_cat.setText(key_e)
                self.ed_val.setText(val_e)
            if kind_e == "sem_file":
                self.rb_avanzata.setChecked(True)
            self.btn_insert.setText("✔  Salva modifica")
            self._mode_guard = False
        self._refresh()

    # ---- helpers ----
    def kind(self):
        for k, rb in self.radios.items():
            if rb.isChecked():
                return k
        return "sem_file"

    def valori_lista(self):
        return [v.strip() for v in self.ed_val.text().split(",") if v.strip()]

    def regex_finale(self):
        if self.rb_semplice.isChecked():
            return genera_regex_semplice(self.valori_lista())
        return self.ed_val.text().strip()

    def _mode_changed(self, checked):
        """Converte il contenuto della casella quando si cambia modalita' semplice/avanzata."""
        if self._mode_guard or not checked:
            return
        testo = self.ed_val.text().strip()
        if self.rb_avanzata.isChecked():
            # semplice -> avanzata: genera la regex dalle parole chiave
            rx = genera_regex_semplice(self.valori_lista())
            if rx:
                self._mode_guard = True
                self.ed_val.setText(rx)
                self._mode_guard = False
        else:
            # avanzata -> semplice: prova a estrarre le parole chiave
            if not testo:
                pass
            else:
                kws = keywords_da_regex(testo)
                if kws is not None:
                    self._mode_guard = True
                    self.ed_val.setText(", ".join(kws))
                    self._mode_guard = False
                else:
                    r = QMessageBox.question(
                        self, "Conversione non possibile",
                        "Questa regex usa costrutti non rappresentabili come semplice elenco "
                        "di parole chiave (varianti, delimitatori, quantificatori...).\n\n"
                        "Passando alla modalita' semplice il contenuto sara' svuotato. Continuare?",
                        QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
                    if r == QMessageBox.Yes:
                        self._mode_guard = True
                        self.ed_val.clear()
                        self._mode_guard = False
                    else:
                        self._mode_guard = True
                        self.rb_avanzata.setChecked(True)
                        self._mode_guard = False
                        return
        self._refresh()

    def _refresh(self):
        kind = self.kind()
        # visibilita' modalita' regex
        self.box_mode.setVisible(kind == "sem_file")
        self.lbl_regex_preview.setVisible(kind == "sem_file")
        self.lbl_legenda.setVisible(kind == "sem_file" and self.rb_semplice.isChecked())
        # etichette/placeholder per tipo
        ph = {
            "sem_file": "es. fattur[ae], nota credito, img#, screen*" if self.rb_semplice.isChecked()
                        else r"es. (?:^|[^a-z0-9])(mia|regex)(?:[^a-z0-9]|$)",
            "estensioni": "es. .pdf, .docx, .odt",
            "cartelle": "es. viaggio, vacanze, ryanair",
            "ext_map_cartelle": "es. .pdf",
            "raggruppamenti": r"es. cliente[\s_-]?([a-z0-9]+)",
        }[kind]
        lab = {
            "sem_file": "Parole chiave (separate da virgola)" if self.rb_semplice.isChecked() else "Espressione regolare",
            "estensioni": "Estensioni (separate da virgola)",
            "cartelle": "Parole chiave (separate da virgola)",
            "ext_map_cartelle": "Estensione prevalente",
            "raggruppamenti": "Regex con gruppo di cattura ( )",
        }[kind]
        self.lbl_val.setText(lab)
        self.ed_val.setPlaceholderText(ph)

        # categoria normalizzata (non serve per ext_map? serve comunque)
        cat = normalizza_categoria(self.ed_cat.text())
        self.lbl_cat_norm.setText(f"→ {cat}" if cat else "")

        # regex preview + validazione
        errore = ""
        if kind == "sem_file":
            rx = self.regex_finale()
            if self.rb_semplice.isChecked():
                self.lbl_regex_preview.setText(f"Regex generata:  {rx}" if rx else "")
            else:
                self.lbl_regex_preview.setText("")
            if rx:
                try:
                    re.compile(rx)
                except re.error as ex:
                    errore = f"Regex non valida: {ex}"
        self._update_test(cat, errore)

    def _update_test(self, cat, errore):
        kind = self.kind()
        righe = [r.strip() for r in self.ed_test.toPlainText().splitlines() if r.strip()]
        out = []
        if errore:
            out.append(f"<span style='color:{RED}'>✖ {errore}</span>")
        elif not righe:
            out.append("")
        else:
            regex = None
            if kind == "sem_file":
                rx = self.regex_finale()
                if rx:
                    try:
                        regex = re.compile(rx, re.IGNORECASE)
                    except re.error:
                        pass
            exts = []
            if kind in ("estensioni", "ext_map_cartelle"):
                exts = [e.lower() if e.startswith(".") else "." + e.lower() for e in self.valori_lista()]
            kws = self.valori_lista() if kind == "cartelle" else []

            rx_ragg = None
            if kind == "raggruppamenti" and self.ed_val.text().strip():
                try:
                    rx_ragg = re.compile(self.ed_val.text().strip(), re.IGNORECASE)
                except re.error:
                    pass

            for r in righe[:12]:
                rl = r.lower()
                if kind == "sem_file":
                    hit = bool(regex and regex.search(r))
                elif kind == "raggruppamenti":
                    hit = bool(rx_ragg and rx_ragg.search(r))
                elif kind == "estensioni":
                    hit = any(rl.endswith(e) for e in exts)
                elif kind == "ext_map_cartelle":
                    hit = any(rl.endswith(e) for e in exts)
                else:
                    hit = any(match_keyword(k.lower(), rl) for k in kws)
                col = GREEN if hit else RED
                sym = "✓" if hit else "✗"
                extra = f"  → {cat}" if hit and cat else ""
                if hit and kind == "raggruppamenti" and rx_ragg:
                    mm = rx_ragg.search(r)
                    gr = sanitizza_gruppo(mm.group(1) if mm.groups() else mm.group(0))
                    extra = f"  → {cat}/<b>{gr or '?'}</b>" if cat else f"  → <b>{gr or '?'}</b>"
                out.append(f"<span style='color:{col}'>{sym} {r}{extra}</span>")
        self.lbl_test_out.setText("<br>".join(out))

    def _insert(self):
        kind = self.kind()
        cat = normalizza_categoria(self.ed_cat.text())
        if not cat:
            QMessageBox.warning(self, "Regola", "Inserisci il nome della categoria.")
            return

        if kind == "sem_file":
            rx = self.regex_finale()
            if not rx:
                QMessageBox.warning(self, "Regola", "Inserisci almeno una parola chiave o una regex.")
                return
            try:
                re.compile(rx)
            except re.error as ex:
                QMessageBox.critical(self, "Regola", f"Regex non valida:\n{ex}")
                return
            key, val = cat, rx
        elif kind == "raggruppamenti":
            rx = self.ed_val.text().strip()
            if not rx:
                QMessageBox.warning(self, "Regola", "Inserisci la regex di raggruppamento.")
                return
            try:
                ngr = re.compile(rx).groups
            except re.error as ex:
                QMessageBox.critical(self, "Regola", f"Regex non valida:\n{ex}")
                return
            if ngr < 1:
                r = QMessageBox.question(
                    self, "Nessun gruppo di cattura",
                    "La regex non contiene gruppi ( ): verrebbe usata l'intera corrispondenza\n"
                    "come nome della sottocartella. Continuare?",
                    QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
                if r != QMessageBox.Yes:
                    return
            key, val = cat, rx
        elif kind == "ext_map_cartelle":
            vals = self.valori_lista()
            if len(vals) != 1:
                QMessageBox.warning(self, "Regola", "Per il fallback serve una sola estensione (es. .pdf).")
                return
            ext = vals[0].lower()
            key = ext if ext.startswith(".") else "." + ext
            val = cat
        else:
            vals = self.valori_lista()
            if not vals:
                QMessageBox.warning(self, "Regola", "Inserisci almeno un valore.")
                return
            if kind == "estensioni":
                vals = [v.lower() if v.startswith(".") else "." + v.lower() for v in vals]
            key, val = cat, ", ".join(vals)

        # inserisci/aggiorna nella vista strutturata e porta la scheda in primo piano
        idx = self.editor.kinds.index(kind)
        if self.edit:
            self.editor.update_rule(kind, self.edit[1], key, val)
        else:
            self.editor.insert_rule(kind, key, val)
        self.accept()
        QMessageBox.information(
            self.mw, "Modifica regola" if self.edit else "Regola inserita",
            f"La regola è stata {'aggiornata' if self.edit else 'aggiunta'} nella scheda "
            f"«{self.editor.tabs.tabText(idx)}».\n"
            "Premi «Salva e applica» per attivarla.")


def main():
    # Su Windows: associa la finestra all'icona dell'exe nella taskbar
    if os.name == "nt":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(f"{APP_NAME}.SmartFileOrganizer")
        except Exception:
            pass
    app = QApplication(sys.argv)
    app.setStyleSheet(qss())
    ico = asset_path("ordinum.ico")
    if ico.exists():
        app.setWindowIcon(QIcon(str(ico)))
    mw = MainWindow()
    mw.show()
    # chiudi la splash screen di PyInstaller ora che la finestra e' visibile
    try:
        import pyi_splash  # type: ignore
        pyi_splash.close()
    except (ImportError, ModuleNotFoundError):
        pass
    # forza il refresh dell'icona della finestra (cache icone Windows al primo avvio)
    if ico.exists():
        QTimer.singleShot(1500, lambda: (mw.setWindowIcon(QIcon(str(ico))), app.setWindowIcon(QIcon(str(ico)))))
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
