class RulesEditorWidget(QWidget):
    def __init__(self, parent, rules, on_save):
        super().__init__(parent)
        self.on_save = on_save
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)

        self.tabs = QTabWidget()
        self.texts = {}
        self.kinds = ["sem_file", "estensioni", "cartelle", "ext_map_cartelle"]
        titles = ["Regole file (regex)", "Estensioni file",
                  "Parole chiave cartelle", "Estensioni cartelle (fallback)"]
        for kind, tit in zip(self.kinds, titles):
            w = QPlainTextEdit()
            w.setObjectName("rules")
            self.texts[kind] = w
            self.tabs.addTab(w, tit)
        lay.addWidget(self.tabs, 1)

        bar = QHBoxLayout()
        bar.addWidget(btn("Salva e applica", "primary", self._save))
        bar.addWidget(btn("Carica da file…", "neutral", self._load_file))
        bar.addWidget(btn("Ripristina default", "neutral", lambda: self.fill(default_rules())))
        bar.addStretch(1)
        lay.addLayout(bar)
        self.fill(rules)

    def fill(self, rules):
        for kind in self.kinds:
            self.texts[kind].setPlainText(HELP_EDITOR[kind] + "\n" + self._dump(kind, rules))

    @staticmethod
    def _dump(kind, rules) -> str:
        lines = []
        for cat, val in rules[kind].items():
            if kind in ("sem_file", "ext_map_cartelle"):
                lines.append(f"{cat} ::: {val}")
            else:
                lines.append(f"{cat} ::: {', '.join(val)}")
        return "\n".join(lines)

    @staticmethod
    def _parse(txt, kind):
        out = {}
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
            if kind in ("sem_file", "ext_map_cartelle"):
                out[cat] = val
            else:
                out[cat] = [v.strip() for v in val.split(",") if v.strip()]
        return out

    def _collect(self):
        rules = {}
        for kind in self.kinds:
            rules[kind] = self._parse(self.texts[kind].toPlainText(), kind)
        for cat, pat in rules["sem_file"].items():
            try:
                re.compile(pat)
            except re.error as ex:
                raise ValueError(f"Regex non valida in '{cat}':\n{ex}")
        return rules

    def _save(self):
        try:
            rules = self._collect()
        except ValueError as ex:
            QMessageBox.critical(self, "Errore nelle regole", str(ex))
            return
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


