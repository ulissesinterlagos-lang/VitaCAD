# -*- coding: utf-8 -*-
"""VitaCAD - patch de escala (lista tipo AutoCAD + captura exata). Uso, na raiz do projeto:
    python aplicar_escala.py            (aplica; cria .bak)
    python aplicar_escala.py --check    (so verifica as ancoras)
Edita: core/layout_ops.py, ui/paper_space.py, ui/layout_manager.py (v3/v3.1)."""
import os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))

LAYOUT_OPS_ADD = '\n\n# ---- escala por lista (v3.2) ----\nSCALE_LIST = [0.01, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 25, 50, 75, 100, 125, 150, 200, 250, 300, 400, 500,\n              750, 1000, 1250, 1500, 2000, 2500, 5000, 10000, 20000, 50000]\n\n\ndef format_scale(n):\n    """N (1:N) -> texto. N < 1 vira ampliacao: 0.5 -> \'2:1\'."""\n    n = float(n)\n    if n >= 1.0 - 1e-12:\n        return "1:%g" % n\n    return "%g:1" % (1.0 / n)\n\n\ndef parse_scale(text, default):\n    """\'1:50\', \'1/50\', \'50\', \'2:1\', \'2/1\' (virgula decimal ok) -> N. Invalido -> default."""\n    t = str(text).strip().replace(",", ".").replace(" ", "")\n    if not t:\n        return default\n    try:\n        for sep in (":", "/"):\n            if sep in t:\n                a, b = t.split(sep, 1)\n                a, b = float(a), float(b)\n                n = b / a\n                return n if n > 0 else default\n        n = float(t)\n        return n if n > 0 else default\n    except (ValueError, ZeroDivisionError):\n        return default\n\n\ndef nearest_standard(n):\n    import math\n    return float(min(SCALE_LIST, key=lambda s: abs(math.log(s / max(n, 1e-12)))))\n\n\ndef capture_view_mode(vp, view_rect, umm, mode="exact"):\n    """mode: \'exact\' = escala exata que mostra toda a vista; \'nearest\' = escala da lista mais proxima."""\n    capture_view(vp, view_rect, umm, False)\n    if mode == "nearest":\n        vp.scale = nearest_standard(vp.scale)\n'

EDITS = {'ui/paper_space.py': [('QMessageBox, QStackedWidget, QTabBar, QToolBar, QVBoxLayout, QWidget)', 'QMessageBox, QStackedWidget, QTabBar, QToolBar, QVBoxLayout, QWidget, QComboBox, QLabel)'), ('        pl.addWidget(self.toolbar)\n', '        self.toolbar.addSeparator()\n        self.toolbar.addWidget(QLabel(" Escala do viewport: "))\n        self.cb_scale = QComboBox()\n        self.cb_scale.setEditable(True)\n        self.cb_scale.setMinimumWidth(110)\n        self.cb_scale.addItems([L.format_scale(n) for n in L.SCALE_LIST])\n        self.cb_scale.setToolTip("Escala do viewport selecionado: escolha na lista ou digite (1:37.5, 2:1)")\n        self.cb_scale.textActivated.connect(lambda t: self.apply_scale_text(t))\n        self.toolbar.addWidget(self.cb_scale)\n        self.scene.selectionChanged.connect(lambda: self._sync_scale_combo())\n        pl.addWidget(self.toolbar)\n'), ('                if it.vp.name == keep_selection:\n                    it.setSelected(True)\n', '                if it.vp.name == keep_selection:\n                    it.setSelected(True)\n        self._sync_scale_combo()\n'), ('    @_guard\n    def new_layout(self):\n', '    def _sync_scale_combo(self):\n        cb = getattr(self, "cb_scale", None)\n        if cb is None:\n            return\n        vp = None\n        for it in self.scene.selectedItems():\n            if isinstance(it, ViewportItem):\n                vp = it.vp\n                break\n        if vp is None:\n            lay = self.layout()\n            vp = lay.viewports[0] if lay and lay.viewports else None\n        old = cb.blockSignals(True)\n        cb.setCurrentText(L.format_scale(vp.scale) if vp is not None else "")\n        cb.blockSignals(old)\n        cb.setEnabled(vp is not None)\n\n    @_guard\n    def apply_scale_text(self, text):\n        lay, vp = self.layout(), self.selected_vp()\n        if lay is None or vp is None:\n            return\n        n = L.parse_scale(text, vp.scale)\n        if abs(n - vp.scale) < 1e-9:\n            self._sync_scale_combo()\n            return\n        self.push_undo()\n        vp.scale = n\n        lay.scale_note = L.format_scale(n)\n        self.rebuild(keep_selection=vp.name)\n        self.win.cli.log("Viewport %s: escala %s (centro mantido)." % (vp.name, L.format_scale(n)))\n\n    @_guard\n    def new_layout(self):\n'), ('    def capture_into_active(self, *_args):\n', '    def capture_into_active(self, mode="exact"):\n        mode = mode if isinstance(mode, str) else "exact"\n'), ('        L.capture_view(target, (r.x(), r.y(), r.width(), r.height()), L.unit_mm(lay), True)\n', '        L.capture_view_mode(target, (r.x(), r.y(), r.width(), r.height()), L.unit_mm(lay), mode)\n'), ('        m.addAction("Capturar vista atual no viewport ativo", lambda: ps.capture_into_active())\n', '        m.addAction("Capturar vista atual (escala exata)", lambda: ps.capture_into_active("exact"))\n        m.addAction("Capturar vista atual (escala da lista mais proxima)", lambda: ps.capture_into_active("nearest"))\n'), ('lab = _text_item(scene, "%s  1:%g" % (vp.name, vp.scale), 0.0, -1.0, 2.6, "#5A6270")', 'lab = _text_item(scene, "%s  %s" % (vp.name, L.format_scale(vp.scale)), 0.0, -1.0, 2.6, "#5A6270")')], 'ui/layout_manager.py': [('                self.tbl.setItem(r, c, QTableWidgetItem(t))\n', '                self.tbl.setItem(r, c, QTableWidgetItem(t))\n            cbs = QComboBox()\n            cbs.setEditable(True)\n            cbs.addItems([L.format_scale(n) for n in L.SCALE_LIST])\n            cbs.setCurrentText(L.format_scale(v.scale))\n            self.tbl.setCellWidget(r, 5, cbs)\n'), ('            v.scale = max(1e-6, _num(g(5), v.scale))\n', '            w5 = self.tbl.cellWidget(r, 5)\n            v.scale = L.parse_scale(w5.currentText() if w5 is not None else g(5), v.scale)\n'), ('        self.ck_std.setChecked(True)\n', '        self.ck_std.setChecked(False)\n')]}


def main():
    check = "--check" in sys.argv
    texts = {}
    for rel, edits in EDITS.items():
        p = os.path.join(ROOT, rel.replace("/", os.sep))
        if not os.path.isfile(p):
            print("ERRO: nao achei", p)
            return 1
        t = open(p, encoding="utf-8").read()
        for i, (old, new) in enumerate(edits):
            n = t.count(old)
            if n != 1:
                print("ERRO: ancora %d de %s aparece %d vez(es) (esperado 1):\n  %r" % (i + 1, rel, n, old[:90]))
                return 1
            t = t.replace(old, new)
        texts[rel] = t
    p_ops = os.path.join(ROOT, "core", "layout_ops.py")
    if not os.path.isfile(p_ops):
        print("ERRO: nao achei", p_ops)
        return 1
    ops = open(p_ops, encoding="utf-8").read()
    if "def parse_scale" not in ops:
        texts["core/layout_ops.py"] = ops.rstrip("\n") + "\n" + LAYOUT_OPS_ADD
    else:
        print("layout_ops.py: ja contem parse_scale (ignorado)")
    for rel, t in texts.items():
        compile(t, rel, "exec")
    if check:
        print("OK (--check): %d arquivo(s) a editar" % len(texts))
        return 0
    for rel, t in texts.items():
        p = os.path.join(ROOT, rel.replace("/", os.sep))
        if not os.path.exists(p + ".bak"):
            open(p + ".bak", "w", encoding="utf-8").write(open(p, encoding="utf-8").read())
        open(p, "w", encoding="utf-8", newline="\n").write(t)
        print("editado:", rel)
    return 0


if __name__ == "__main__":
    sys.exit(main())
