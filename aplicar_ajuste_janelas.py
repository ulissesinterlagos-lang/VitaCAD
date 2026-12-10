"""python aplicar_ajuste_janelas.py [--check] [--reverter]
Ajusta ui/via_dialog.py: a janela passa a caber na area util da tela (sem cobrir a barra do Windows), com barras de rolagem nas abas Secoes
e Gerar via; o botao Aplicar / salvar secao fica sempre visivel. Backup .bak.janela, idempotente, gravacao atomica, CRLF preservado."""
import os
import py_compile
import re
import sys
import tempfile

TARGET = os.path.join("ui", "via_dialog.py")
TAG = "_ajustar_tamanho"

METHODS = '        def _scroll(self, widget):\n            sa = QScrollArea()\n            sa.setWidgetResizable(True)\n            sa.setFrameShape(QFrame.Shape.NoFrame)\n            sa.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)\n            sa.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)\n            sa.setWidget(widget)\n            return sa\n\n        def _ajustar_tamanho(self):\n            try:\n                from PySide6.QtGui import QGuiApplication\n                scr = None\n                try:\n                    scr = win.screen()\n                except Exception:\n                    scr = None\n                scr = scr or QGuiApplication.primaryScreen()\n                av = scr.availableGeometry()\n                w = max(560, min(980, av.width() - 40))\n                h = max(360, min(720, av.height() - 90))\n                self.resize(w, h)\n                self.move(av.left() + max(0, (av.width() - w) // 2), av.top() + max(0, (av.height() - h) // 2 - 20))\n            except Exception:\n                self.resize(900, 600)\n\n'

PLAIN = (
    ("            self.resize(980, 720)\n", "            self.setMinimumSize(560, 360)\n            self._ajustar_tamanho()\n"),
    ("            self.out.setMaximumHeight(150)\n", "            self.out.setMaximumHeight(110)\n"),
    ("QListWidget, QMessageBox, QPushButton, QSplitter,", "QFrame, QListWidget, QMessageBox, QPushButton, QScrollArea, QSplitter,"),
    ("            dir_ = QVBoxLayout()\n            form = QFormLayout()\n            self.nome = QLineEdit()\n",
     "            corpo = QWidget()\n            dir_ = QVBoxLayout(corpo)\n            dir_.setContentsMargins(0, 0, 6, 0)\n            form = QFormLayout()\n            self.nome = QLineEdit()\n"),
    ('            bt = QHBoxLayout()\n            ba = QPushButton("Aplicar / salvar secao")\n            ba.setObjectName("accent")\n'
     '            ba.clicked.connect(lambda _=False: self.aplicar())\n            bt.addWidget(ba)\n            bt.addStretch(1)\n            dir_.addLayout(bt)\n            lay.addLayout(dir_, 3)\n            return w\n',
     '            coluna = QVBoxLayout()\n            coluna.addWidget(self._scroll(corpo), 1)\n            bt = QHBoxLayout()\n            ba = QPushButton("Aplicar / salvar secao")\n            ba.setObjectName("accent")\n'
     '            ba.clicked.connect(lambda _=False: self.aplicar())\n            bt.addWidget(ba)\n            bt.addStretch(1)\n            coluna.addLayout(bt)\n            lay.addLayout(coluna, 3)\n            return w\n'),
    ("            lay.addWidget(self.tab, 1)\n", "            self.tab.setMinimumHeight(110)\n            lay.addWidget(self.tab, 1)\n"),
    ("            lay.addLayout(bt2)\n            return w\n", "            lay.addLayout(bt2)\n            return self._scroll(w)\n"),
)
SECTION = re.compile(r"^        # -+ aba secoes\r?\n", re.M)


def transform(text):
    if TAG in text:
        return text, "ja aplicado"
    nl = "\r\n" if "\r\n" in text else "\n"
    t = text.replace("\r\n", "\n")
    for old, new in PLAIN:
        if t.count(old) != 1:
            return None, "ancora nao encontrada/unica: %r" % old[:60]
        t = t.replace(old, new)
    m = SECTION.search(t)
    if m is None:
        return None, "ancora '# --- aba secoes' nao encontrada"
    t = t[:m.start()] + METHODS + t[m.start():]
    return t.replace("\n", nl), "ok"


def wr(path, data):
    with open(path + ".tmp", "wb") as fh:
        fh.write(data)
    os.replace(path + ".tmp", path)


def main(argv):
    p = os.path.join(os.getcwd(), TARGET)
    bak = p + ".bak.janela"
    if "--reverter" in argv:
        if not os.path.isfile(bak):
            print("sem backup para reverter.")
            return 1
        with open(bak, "rb") as fh:
            wr(p, fh.read())
        print("via_dialog.py restaurado.")
        return 0
    if not os.path.isfile(p):
        print("ui/via_dialog.py nao encontrado: rode na raiz do projeto.")
        return 2
    with open(p, "rb") as fh:
        raw = fh.read()
    new, msg = transform(raw.decode("utf-8"))
    print("ui/via_dialog.py:", msg)
    if new is None:
        return 1
    if new == raw.decode("utf-8"):
        return 0
    fd, tmp = tempfile.mkstemp(suffix=".py")
    os.close(fd)
    try:
        with open(tmp, "wb") as fh:
            fh.write(new.encode("utf-8"))
        py_compile.compile(tmp, doraise=True)
    except py_compile.PyCompileError as exc:
        print("resultado nao compila (%s). Nada alterado." % exc)
        return 1
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    if "--check" in argv:
        print("OK: seria alterado.")
        return 0
    if not os.path.exists(bak):
        wr(bak, raw)
    wr(p, new.encode("utf-8"))
    print("aplicado. Reverter: python aplicar_ajuste_janelas.py --reverter")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
