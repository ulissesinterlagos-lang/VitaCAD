# aplicar_cogo_cpoint_fix.py
# Corrige CPOINT: parsing de múltiplas opções/coordenadas na mesma linha, regex guloso, cancel cleanup
# Uso: python aplicar_cogo_cpoint_fix.py [--check] [--reverter]

import sys, os, re, shutil, argparse
from pathlib import Path

FILE = "core/cogo_cmd.py"
BAK_SUF = ".bak.cpointfix"

# Lê o arquivo preservando line endings (CRLF no Windows)
def read_file(path):
    with open(path, 'r', encoding='utf-8', newline='') as f:
        return f.read()

def write_file(path, content):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(content)

# Âncoras EXATAS do arquivo original (com CRLF)
# O strip é: .strip("\"'")  -> aspas dupla, aspas simples
ANCHORS = {
    "submit_old": (
        '    def submit(self, text):\r\n'
        '        t = (text or "").strip()\r\n'
        '        if not t:\r\n'
        '            self.confirm()\r\n'
        '            return True\r\n'
        '        m = OPT_RX.match(t)\r\n'
        '        if m:\r\n'
        '            k, v = m.group(1).lower(), m.group(2).strip().strip("\\"\'")\r\n'
        '            if k in ("z", "cota"):\r\n'
        '                n = T._num(v)\r\n'
        '                if n is None:\r\n'
        '                    self.cm.cli.log("CPOINT: cota invalida.")\r\n'
        '                else:\r\n'
        '                    self.opts["z"] = n\r\n'
        '            elif k in ("cod", "codigo"):\r\n'
        '                self.opts["code"] = v[:200]\r\n'
        '            elif k in ("desc", "descricao"):\r\n'
        '                self.opts["desc"] = v[:200]\r\n'
        '            else:\r\n'
        '                if v and not T._NAME_RX.match(v):\r\n'
        '                    self.cm.cli.log("CPOINT: prefixo invalido.")\r\n'
        '                else:\r\n'
        '                    self.opts["prefix"] = v\r\n'
        '            self.prompt()\r\n'
        '            return True\r\n'
        '        parts = [x for x in NUM_SPLIT.split(t) if x]\r\n'
        '        nums = [T._num(x) for x in parts]\r\n'
        '        if 2 <= len(parts) <= 3 and all(n is not None for n in nums) and not t.startswith("@"):\r\n'
        '            self.create(nums[0], nums[1], nums[2] if len(nums) == 3 else None)\r\n'
        '            return True\r\n'
        '        return False'
    ),
    "submit_new": (
        '    def submit(self, text):\r\n'
        '        t = (text or "").strip()\r\n'
        '        if not t:\r\n'
        '            self.confirm()\r\n'
        '            return True\r\n'
        '        # Divide a linha em tokens (respeita aspas) e processa cada um\r\n'
        '        tokens = T.split_args(t)\r\n'
        '        for tok in tokens:\r\n'
        '            m = OPT_RX.match(tok)\r\n'
        '            if m:\r\n'
        '                k, v = m.group(1).lower(), m.group(2).strip().strip("\\"\'")\r\n'
        '                if k in ("z", "cota"):\r\n'
        '                    n = T._num(v)\r\n'
        '                    if n is None:\r\n'
        '                        self.cm.cli.log("CPOINT: cota invalida.")\r\n'
        '                    else:\r\n'
        '                        self.opts["z"] = n\r\n'
        '                elif k in ("cod", "codigo"):\r\n'
        '                    self.opts["code"] = v[:200]\r\n'
        '                elif k in ("desc", "descricao"):\r\n'
        '                    self.opts["desc"] = v[:200]\r\n'
        '                else:\r\n'
        '                    if v and not T._NAME_RX.match(v):\r\n'
        '                        self.cm.cli.log("CPOINT: prefixo invalido.")\r\n'
        '                    else:\r\n'
        '                        self.opts["prefix"] = v\r\n'
        '                continue\r\n'
        '            # Não é opção: tenta interpretar como coordenadas\r\n'
        '            parts = [x for x in NUM_SPLIT.split(tok) if x]\r\n'
        '            nums = [T._num(x) for x in parts]\r\n'
        '            if 2 <= len(parts) <= 3 and all(n is not None for n in nums) and not tok.startswith("@"):\r\n'
        '                self.create(nums[0], nums[1], nums[2] if len(nums) == 3 else None)\r\n'
        '                return True\r\n'
        '            # Token não reconhecido\r\n'
        '            self.cm.cli.log(f"CPOINT: token invalido: {tok}")\r\n'
        '        self.prompt()\r\n'
        '        return True'
    ),
    "opt_rx_old": 'OPT_RX = re.compile(r"^(z|cota|cod|codigo|desc|descricao|nome|prefixo)\\s*=\\s*(.*)$", re.I)',
    "opt_rx_new": 'OPT_RX = re.compile(r"^(z|cota|cod|codigo|desc|descricao|nome|prefixo)\\s*=\\s*(.*?)$", re.I)',
    "finish_old": (
        '        def finish(msg=None):\r\n'
        '            cm._cg = None\r\n'
        '            try:\r\n'
        '                from core import area_fillet_cmd as A\r\n'
        '                A.set_pick(cm, False)\r\n'
        '            except Exception:\r\n'
        '                pass\r\n'
        '            o_finish(msg)'
    ),
    "finish_new": (
        '        def finish(msg=None):\r\n'
        '            cm._cg = None\r\n'
        '            cm._cmd = None\r\n'
        '            cm._step = 0\r\n'
        '            try:\r\n'
        '                from core import area_fillet_cmd as A\r\n'
        '                A.set_pick(cm, False)\r\n'
        '            except Exception:\r\n'
        '                pass\r\n'
        '            o_finish(msg)'
    ),
    "start_cpoint_old": (
        '            if head == "CPOINT":\r\n'
        '                cm.cancel(silent=True)\r\n'
        '                s = cm._cg = PointSession(cm, win)\r\n'
        '                s.begin()\r\n'
        '                for a in args:\r\n'
        '                    s.submit(a)\r\n'
        '                return'
    ),
    "start_cpoint_new": (
        '            if head == "CPOINT":\r\n'
        '                cm.cancel(silent=True)\r\n'
        '                cm._cg = None\r\n'
        '                cm._cmd = None\r\n'
        '                cm._step = 0\r\n'
        '                s = cm._cg = PointSession(cm, win)\r\n'
        '                s.begin()\r\n'
        '                for a in args:\r\n'
        '                    s.submit(a)\r\n'
        '                return'
    ),
}

def apply_patch(check_only=False, revert=False):
    path = Path(FILE)
    if not path.exists():
        print(f"ERRO: {FILE} não encontrado")
        return False

    content = read_file(path)
    original = content

    if revert:
        bak = Path(str(path) + BAK_SUF)
        if bak.exists():
            content = read_file(bak)
            write_file(path, content)
            print(f"Revertido: {FILE} restaurado de {bak}")
            return True
        else:
            print(f"ERRO: backup {bak} não encontrado")
            return False

    # Verificar se já aplicado
    already = all(new in content for new in [ANCHORS["submit_new"], ANCHORS["opt_rx_new"], ANCHORS["finish_new"], ANCHORS["start_cpoint_new"]])
    if already:
        print("Patch já aplicado.")
        if check_only:
            return True
        return False

    # Aplicar patches com substituição exata
    changes = 0
    for key in ["submit", "opt_rx", "finish", "start_cpoint"]:
        old = ANCHORS[f"{key}_old"]
        new = ANCHORS[f"{key}_new"]
        if old in content:
            content = content.replace(old, new)
            changes += 1
            print(f"  ✓ {key}")
        else:
            print(f"  ✗ Âncora {key} NÃO ENCONTRADA")
            return False

    if changes == 0:
        print("Nenhuma alteração feita.")
        return False

    if check_only:
        print("--check: alterações seriam aplicadas (dry-run).")
        return True

    # Backup
    bak = Path(str(path) + BAK_SUF)
    write_file(bak, original)
    print(f"Backup: {bak}")

    # Gravar
    write_file(path, content)
    print(f"Patch aplicado: {FILE} ({changes} blocos)")
    return True

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="Apenas verifica se aplicaria (dry-run)")
    ap.add_argument("--reverter", action="store_true", help="Restaura backup .bak.cpointfix")
    args = ap.parse_args()

    ok = apply_patch(check_only=args.check, revert=args.reverter)
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()