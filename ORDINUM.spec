# -*- mode: python ; coding: utf-8 -*-
# Build snella di ORDINUM: esclude i moduli Qt non usati (l'app e' solo QtWidgets).
# Dimostrazione della riduzione: da ~133 MB decompressi a ~75 MB, exe da ~53 a ~30 MB.

MODULI_ESCLUSI = [
    # tkinter e reliquie della vecchia GUI
    "tkinter", "_tkinter", "turtle", "turtledemo",
    # sottomoduli Qt inutilizzati (l'app usa solo QtCore, QtGui, QtWidgets)
    "PySide6.QtQml", "PySide6.QtQuick", "PySide6.QtQuickWidgets",
    "PySide6.QtPdf", "PySide6.QtPdfWidgets",
    "PySide6.QtNetwork", "PySide6.QtOpenGL", "PySide6.QtOpenGLWidgets",
    "PySide6.QtSvg", "PySide6.QtSvgWidgets", "PySide6.QtSql", "PySide6.QtTest",
    "PySide6.QtDesigner", "PySide6.QtHelp", "PySide6.QtUiTools", "PySide6.QtXml",
    "PySide6.QtPrintSupport", "PySide6.QtConcurrent", "PySide6.QtDBus",
    "PySide6.QtWebEngineCore", "PySide6.QtWebEngineWidgets", "PySide6.QtWebEngineQuick",
    "PySide6.QtMultimedia", "PySide6.QtMultimediaWidgets",
    "PySide6.Qt3DCore", "PySide6.Qt3DRender", "PySide6.Qt3DInput", "PySide6.Qt3DLogic",
    "PySide6.Qt3DAnimation", "PySide6.Qt3DExtras", "PySide6.QtCharts",
    "PySide6.QtDataVisualization", "PySide6.QtBluetooth", "PySide6.QtNfc",
    "PySide6.QtPositioning", "PySide6.QtLocation", "PySide6.QtSensors",
    "PySide6.QtSerialPort", "PySide6.QtWebSockets", "PySide6.QtWebView",
    "PySide6.QtTextToSpeech", "PySide6.QtRemoteObjects", "PySide6.QtScxml",
    "PySide6.QtStateMachine", "PySide6.QtVirtualKeyboard",
]

# pattern (minuscoli) sui percorsi dei binari da eliminare dal bundle
BLOCCA_BINARI = (
    "opengl32sw.dll",      # renderer OpenGL software da 20 MB: inutile per un'app widgets
    "qt6quick", "qt6qml", "qt6pdf", "qt6network", "qt6opengl", "qt6svg",
    "qt6virtualkeyboard", "qt6designer", "qt6help", "qt6labs", "qt6lottie",
    "qt6concurrent", "qt6dbus", "qt6printsupport", "qt6sql", "qt6test",
    "qt6xml", "qt6uitools", "qt6statemachine", "qt6scxml",
    "plugins\\tls", "plugins/tls",          # backend TLS: l'app non fa rete
    "networkinformation",                    # plugin di rete
    "qtuiotouchplugin", "qtvirtualkeyboardplugin",
    "qdirect2d",                             # piattaforma alternativa: resta qwindows
    "qtiff.dll", "qpdf.dll", "qsvg",         # imageformat mai usati (icone solo png/ico)
    "_tcl_data", "_tk_data", "tcl86t", "tk86t",  # runtime tcl/tk della vecchia GUI
)

# OpenSSL di Qt (non le copie -x64 di CPython, che servono a hashlib per lo SHA-256)
BINARI_ESATTI_DA_RIMUOVERE = {"libcrypto-3.dll", "libssl-3.dll"}


def _tenere_binario(entry):
    nome = entry[0].lower()
    base = nome.replace("\\", "/").split("/")[-1]
    if base in BINARI_ESATTI_DA_RIMUOVERE:
        return False
    return not any(p in nome for p in BLOCCA_BINARI)


def _tenere_dati(entry):
    # dati di runtime di tcl/tk trascinati da tkinter
    return not entry[0].lower().startswith(("_tcl_data", "_tk_data"))


import sys as _sys, os as _os
_extra_bin = []
for _f in ("libcrypto-3-x64.dll", "libssl-3-x64.dll"):
    for _dir in (_os.path.join(_sys.base_prefix, "DLLs"), _sys.base_prefix):
        _p = _os.path.join(_dir, _f)
        if _os.path.exists(_p):
            _extra_bin.append((_p, "."))
            break

a = Analysis(
    ['riordino_app.py'],
    pathex=[],
    binaries=_extra_bin,
    datas=[('assets', 'assets')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=MODULI_ESCLUSI,
    noarchive=False,
    optimize=0,
)
a.binaries = [b for b in a.binaries if _tenere_binario(b)]
a.datas = [d for d in a.datas if _tenere_dati(d)]

pyz = PYZ(a.pure)
splash = Splash(
    'assets/splash.png',
    binaries=a.binaries,
    datas=a.datas,
    text_pos=None,
    text_size=12,
    minify_script=True,
    always_on_top=True,
)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    splash,
    splash.binaries,
    [],
    name='ORDINUM',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['assets/ordinum.ico'],
)
