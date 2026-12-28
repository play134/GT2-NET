#!/usr/bin/env python3
"""
make_release.py - gera o patcher do release a partir dos EXEs compilados nas pastas de trabalho.

  python release/make_release.py VERSAO

Le o executavel original (analysis/extracted/SCUS_944.55) e o com patch (build/gt2_net.exe) e grava release/dist/GT2-NET-patcher.py, que contem so as diferencas
(nenhum dado do jogo: as imagens do menu sao montadas a partir do CD do jogador).
"""
import base64
import hashlib
import os
import struct
import sys
import zlib
import json
import glob
import re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gt2_banners

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GAMES = [
    ("gt2", "Gran Turismo 2 (Arcade Mode, USA, SCUS-94455 v1.1)", "SCUS_944.55", "gt2_net.exe"),
]


def diff(orig, new):
    if len(orig) != len(new):
        raise SystemExit("tamanhos diferentes")
    out, i = bytearray(), 0
    while i < len(orig):
        if orig[i] == new[i]:
            i += 1
            continue
        j = i
        while j < len(orig) and (orig[j] != new[j] or new[j + 1:j + 9] != orig[j + 1:j + 9]):
            j += 1
        out += struct.pack("<II", i, j - i) + new[i:j]
        i = j
    return base64.b64encode(zlib.compress(bytes(out), 9)).decode()


def main():
    version = sys.argv[1] if len(sys.argv) > 1 else "dev"
    lines = ["{"]
    for key, name, slus, exe in GAMES:
        orig = open(os.path.join(ROOT, "analysis", "extracted", slus), "rb").read()
        new = open(os.path.join(ROOT, "build", exe), "rb").read()
        # banners: sai do diff (volta o byte original); o patcher monta a partir do CD
        ban = open(os.path.join(ROOT, "build", "banners.bin"), "rb").read()
        boff = new.find(ban)
        if boff < 0 or new.find(ban, boff + 1) >= 0:
            raise SystemExit("banners.bin nao encontrado (ou repetido) no executavel")
        cue = glob.glob(os.path.join(ROOT, "disc", "*.cue"))[0]
        track = os.path.join(os.path.dirname(cue), re.search(r'FILE "(.+)"', open(cue).read()).group(1))
        with open(track, "rb") as f:
            tim = gt2_banners.vol_read(f, gt2_banners.TIM_PATH)
        ov, k = gt2_banners.make_overrides(tim, ban)
        if gt2_banners.build(tim, ov) != ban:
            raise SystemExit("banners: reconstrucao a partir do CD nao confere")
        banners = {"offset": boff, "sha256": hashlib.sha256(ban).hexdigest(),
                   "tim_sha256": hashlib.sha256(tim).hexdigest(), "overrides": base64.b64encode(ov).decode()}
        print("banners @0x%x: %d pixels do texto/sombra, %d bytes" % (boff, k, len(ov)))
        masked = new[:boff] + orig[boff:boff + len(ban)] + new[boff + len(ban):]
        p = diff(orig, masked)
        print("%-6s %-14s diff %6d bytes" % (key, exe, len(p)))
        chunks = "\n".join('        "%s"' % p[i:i + 76] for i in range(0, len(p), 76))
        lines.append('    "%s": ("%s", "%s", "%s", %d, "%s",\n%s),' % (
            key, name, slus, hashlib.sha256(orig).hexdigest(), len(orig), hashlib.sha256(new).hexdigest(), chunks))
    lines.append("}")
    src = open(os.path.join(HERE, "patcher_template.py"), encoding="utf-8").read()
    code = open(os.path.join(HERE, "gt2_banners.py"), encoding="utf-8").read()
    code = "\n".join(l for l in code.splitlines() if not l.startswith(("import ", "from ")))
    src = (src.replace("@@VERSION@@", version).replace("@@GAMES@@", "\n".join(lines))
              .replace("@@BANNERS@@", repr(banners)).replace("@@BANNERS_CODE@@", code))
    # versoes anteriores (release/versions.json): o patcher avisa quem aplicar em cima de uma imagem antiga
    vpath = os.path.join(HERE, "versions.json")
    vers = json.load(open(vpath)) if os.path.exists(vpath) else {}
    src = src.replace("@@OLD@@", repr({k: v for k, v in vers.items() if k != version}))
    os.makedirs(os.path.join(HERE, "dist"), exist_ok=True)
    out = os.path.join(HERE, "dist", "GT2-NET-patcher.py")
    open(out, "w", encoding="utf-8", newline="\n").write(src)
    print("gerado:", out)
    vers[version] = hashlib.sha256(open(os.path.join(ROOT, "build", GAMES[0][3]), "rb").read()).hexdigest()
    json.dump(vers, open(vpath, "w"), indent=1)


if __name__ == "__main__":
    main()
