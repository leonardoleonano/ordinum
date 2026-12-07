# ORDINUM — Smart File Organizer

App standalone Windows (GUI Qt/PySide6, stile Fluent) per organizzare file e sottocartelle
dentro una cartella madre.

## Funzionalità

- **Sidebar di navigazione**: Organizza cartella · Regole · Impostazioni · Log · Aiuto
- Scelta della cartella (Sfoglia, o bottoni rapidi Download/Documenti)
- Regole attivabili/disattivabili singolarmente (schede File / Estensioni / Cartelle)
- Opzioni: sottocartella per anno, rilevamento duplicati (SHA-256)
- **Analizza cartella**: simulazione dry-run con tabella elemento → destinazione,
  motivo, tipo, dimensione + statistiche (totale, duplicati, saltati, dimensione)
- **Esegui riordino**: esecuzione reale con conferma
- **Report per IA**: genera un prompt con l'elenco dei file da dare a un'IA per
  farsi proporre nuove regole in formato `regole.json`
- Barra di avanzamento + log collassabile (pagina dedicata con log completo),
  salvato in `_log_riordino_*.txt`

## Regole personalizzabili

- Pagina **"Regole di organizzazione"**: editor a schede con un rigo per regola
  (`CATEGORIA ::: regex` oppure `CATEGORIA ::: valore1, valore2`).
- Le regole vengono salvate in **`regole.json`** accanto all'exe (o allo script):
  modificabili anche a mano o distribuibili con la app.
- "Carica da file..." importa un `regole.json` esterno; "Ripristina default"
  torna alle regole integrate.

### Report per IA

Genera un testo con nomi di file/cartelle, conteggi per estensione e un prompt
già pronto per un'IA. Il JSON restituito si importa con "Carica da file...".

Formato `regole.json`:

```json
{
  "sem_file":        {"_Categoria": "regex sul nome file", "...": "..."},
  "estensioni":      {"_Categoria": [".pdf", ".doc"]},
  "cartelle":        {"_Categoria": ["parola1", "parola2"]},
  "ext_map_cartelle": {".pdf": "_PDF"}
}
```

## Uso rapido (senza exe)

```
python riordino_app.py
```

## Creare l'eseguibile Windows

Su un PC Windows con Python installato:

1. Apri `build_exe.bat` (doppio click)
2. L'exe sarà in `dist\ORDINUM.exe` — icona e assets inclusi, non richiede Python

## Struttura destinazione

```
Cartella madre\
  _Amministrazione_Fatture\2024\fattura.pdf
  _Lavoro_Charter\Documenti_Viaggio\2025\voucher.pdf
  _Immagini\Foto_Smartphone_WA\2023\IMG_20230101.jpg
  _PDF\2022\_duplicati\documento (1).pdf
```

Le cartelle di output iniziano con `_` e non vengono mai ri-organizzate.
I file con lo stesso contenuto e nome normalizzato (es. `file (1).pdf` = `file.pdf`)
vengono spostati in `_duplicati` invece di sovrascrivere.
