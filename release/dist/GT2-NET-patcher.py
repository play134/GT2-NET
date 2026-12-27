#!/usr/bin/env python3
"""
GT2-NET patcher - Gran Turismo 2 (Arcade Mode, USA, SCUS-94455 v1.1) com link pela internet

Aplica o patch de jogo online numa COPIA do seu CD (bin/cue). O CD original nao e alterado.

  python GT2-NET-patcher.py "Gran Turismo 2 (Arcade Mode) (v1.1).cue"
  python GT2-NET-patcher.py JOGO.cue --out PASTA

Tambem funciona arrastando o .cue para cima do patcher.
Este arquivo nao contem dados do jogo: so as diferencas do patch.
"""
import argparse
import base64
import hashlib
import os
import re
import shutil
import struct
import sys
import zlib

VERSION = "v0.9"
# jogo -> (nome, executavel no CD, sha256 do original, tamanho, sha256 do resultado, diff comprimido)
GAMES = {
    "gt2": ("Gran Turismo 2 (Arcade Mode, USA, SCUS-94455 v1.1)", "SCUS_944.55", "43ebc26665d088ad87af1aea67c7f359a6c0a9ed9809d1f143e268b350ad69cc", 628736, "1deedde12b3e29f2bdc88c5dc8c498af169150d178120c77c4e8832e3e677957",
        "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"
        "tin+o++DkcCWX/jF6/Sjgf8HA/lldw=="),
}
# imagens da tela Link 2 Players / Local: o fundo sai do CD do jogador (GT2.VOL), o release leva so o texto
BANNER_PATCH = {'offset': 200704, 'sha256': 'd7124e6500a0cf33cd400e27e1e99da883ce3c6bea332f540e2a6d1f8fba69bb', 'tim_sha256': 'e2eb2abb8cfad98e3a0241429940454088f20ff9e21866e32b3cc5f48906d81b', 'overrides': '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'}

# ---------------- banners (release/gt2_banners.py) ----------------
# gt2_banners.py - fundo dos banners da tela Link 2 Players / Local, calculado a partir do CD do jogador.
# Mesma conta de tools/banners.py, mas lendo arcade/arc_panels_uk.tim do GT2.VOL em vez de uma copia da VRAM.
# O release leva so o que e do patch: os pixels do texto e da sombra (OVERRIDES) e a paleta nova (TAIL).

VOL_LBA = 473                      # GT2.VOL no disco
TIM_PATH = "arcade/arc_panels_uk.tim"
TIM_VRAM_X = 384                   # o jogo carrega este TIM na VRAM em (384, 0)
BANNERS = {3: (0, 0x3FDB, 7), 4: (85, 0x3FDC, 7)}   # v, CLUT, pagina (tabela da overlay 2, 0x3f774)


def vol_read(f, path, raw=2352):
    def sec(l, n):
        f.seek(l * raw)
        d = f.read(raw * n)
        return b"".join(d[i * raw + 24:i * raw + 2072] for i in range(n))
    h = sec(VOL_LBA, 600)
    n1 = (0xA800 - 0x14) // 4
    off = struct.unpack_from("<%dI" % n1, h, 0x14)
    t = h[0xA800:off[1] & ~2047]
    entries, starts, par = {}, {}, ""
    for i in range(0, len(t) - 31, 32):
        e = t[i:i + 32]
        if i // 32 in starts:
            par = starts[i // 32]
        _, ix, fl = struct.unpack_from("<IHB", e)
        nm = e[7:].split(b"\0")[0].decode("latin1")
        if nm == "..":
            continue
        if fl & 1:
            starts[ix] = par + nm + "/"
        else:
            entries[par + nm] = ix
    ix = entries[path]
    p = off[ix] & ~2047
    sz = (off[ix + 1] & ~2047) - p - (off[ix] & 2047)
    d = sec(VOL_LBA + p // 2048, (sz + 2047) // 2048)[:sz]
    if d[:2] == b"\x1f\x8b":
        d = zlib.decompressobj(31).decompress(d)
    return d


def tim_vram(tim):
    """VRAM (1024 x 512 palavras) com o TIM onde o jogo o carrega."""
    if struct.unpack_from("<II", tim, 0) != (0x10, 0):
        raise ValueError("TIM inesperado")
    _, _, _, w, h = struct.unpack_from("<I4H", tim, 8)
    v = [0] * (1024 * 512)
    px = struct.unpack_from("<%dH" % (w * h), tim, 20)
    for y in range(h):
        v[y * 1024 + TIM_VRAM_X:y * 1024 + TIM_VRAM_X + w] = px[y * w:(y + 1) * w]
    return v


def _banner(v, vv, cl, pg):
    P = v[(cl >> 6) * 1024 + (cl & 63) * 16:][:16]
    px, py = (pg & 15) * 64, (pg >> 4 & 1) * 256
    L = lambda c: ((c & 31) * .3 + (c >> 5 & 31) * .59 + (c >> 10 & 31) * .11) / 31
    return [[L(P[v[(py + vv + y) * 1024 + px + (x >> 2)] >> ((x & 3) * 4) & 15]) for x in range(256)] for y in range(85)]


def _lerp(r, x):
    i = min(int(x), 254)
    f = x - i
    return r[i] * (1 - f) + r[i + 1] * f


def background(tim):
    """Nibbles (2 x 85 x 256) que o banners.py daria sem texto: luminancia do banner do jogo, espelhada."""
    v = tim_vram(tim)
    road, rally = _banner(v, *BANNERS[3]), _banner(v, *BANNERS[4])
    A = [[_lerp(r, 138 + (x - 128) * 117 / 127) if x > 127 else _lerp(r, 138 + (127 - x) * 117 / 127)
          for x in range(256)] for r in road]
    B = [[r[x] if x >= 68 else _lerp(r, 68 + (67 - x)) for x in range(256)] for r in rally]
    out = []
    for bg in (A, B):
        mx = max(max(r) for r in bg)
        for row in bg:
            out += [min(10, int(row[x] / mx * 10 + .5)) for x in range(256)]
    return out


def pack(nibbles, tail):
    o = bytearray()
    for i in range(0, len(nibbles), 4):
        o += struct.pack("<H", nibbles[i] | nibbles[i + 1] << 4 | nibbles[i + 2] << 8 | nibbles[i + 3] << 12)
    return bytes(o) + tail


def unpack(banners):
    n = []
    for (w,) in struct.iter_unpack("<H", banners[:2 * 85 * 128]):
        n += [w & 15, w >> 4 & 15, w >> 8 & 15, w >> 12]
    return n, banners[2 * 85 * 128:]


def build(tim, overrides):
    """banners.bin: fundo do CD + pixels do texto/sombra + paleta (overrides = zlib(pos:2 val:1 ..., tail))."""
    d = zlib.decompress(overrides)
    k, = struct.unpack_from("<H", d, 0)
    n = background(tim)
    for j in range(k):
        pos, val = struct.unpack_from("<HB", d, 2 + 3 * j)
        n[pos] = val
    return pack(n, d[2 + 3 * k:])


def make_overrides(tim, banners):
    want, tail = unpack(banners)
    bg = background(tim)
    diff = [(i, w) for i, (b, w) in enumerate(zip(bg, want)) if b != w]
    d = struct.pack("<H", len(diff)) + b"".join(struct.pack("<HB", i, w) for i, w in diff) + tail
    return zlib.compress(d, 9), len(diff)


RAW = 2352

# ---------------- EDC / ECC (Mode 2 Form 1) ----------------
EDC_LUT = []
for _i in range(256):
    _e = _i
    for _ in range(8):
        _e = (_e >> 1) ^ (0xD8018001 if _e & 1 else 0)
    EDC_LUT.append(_e)
ECC_F = [0] * 256
ECC_B = [0] * 256
for _i in range(256):
    _j = ((_i << 1) ^ (0x11D if _i & 0x80 else 0)) & 0xFF
    ECC_F[_i] = _j
    ECC_B[_i ^ _j] = _i


def edc(data):
    e = 0
    for b in data:
        e = (e >> 8) ^ EDC_LUT[(e ^ b) & 0xFF]
    return e


def ecc_block(src, major_count, minor_count, major_mult, minor_inc):
    size = major_count * minor_count
    out = bytearray(major_count * 2)
    for major in range(major_count):
        index = (major >> 1) * major_mult + (major & 1)
        a = b = 0
        for _ in range(minor_count):
            t = src[index]
            index += minor_inc
            if index >= size:
                index -= size
            a ^= t
            b ^= t
            a = ECC_F[a]
        a = ECC_B[ECC_F[a] ^ b]
        out[major] = a
        out[major + major_count] = a ^ b
    return out


def fix_mode2_form1(sector):
    struct.pack_into("<I", sector, 0x818, edc(sector[0x10:0x818]))
    addr = bytes(sector[12:16])
    sector[12:16] = b"\0\0\0\0"
    sector[0x81C:0x81C + 172] = ecc_block(sector[0x0C:0x0C + 2340], 86, 24, 2, 86)
    sector[0x8C8:0x8C8 + 104] = ecc_block(sector[0x0C:0x0C + 2340 + 172], 52, 43, 86, 88)
    sector[12:16] = addr
    return sector


# ---------------- disco ----------------
def parse_cue(path):
    base = os.path.dirname(os.path.abspath(path))
    files = []
    for line in open(path, encoding="latin-1"):
        m = re.match(r'\s*FILE\s+"(.+)"\s+BINARY', line, re.I)
        if m:
            files.append(os.path.join(base, m.group(1)))
    if not files:
        raise SystemExit("Nenhum arquivo BINARY no .cue")
    for f in files:
        if not os.path.isfile(f):
            raise SystemExit("Arquivo do .cue nao encontrado: " + f)
    return files


def find_file(f, iso_path):
    def form1(lba):
        f.seek(lba * RAW + 24)
        return f.read(2048)

    pvd = form1(16)
    if pvd[1:6] != b"CD001":
        raise SystemExit("A primeira faixa nao e uma imagem MODE2/2352 de PS1")
    root = pvd[156:190]
    lba, size = struct.unpack_from("<I", root, 2)[0], struct.unpack_from("<I", root, 10)[0]
    for part in [p for p in iso_path.upper().split("/") if p]:
        data = b"".join(form1(lba + i) for i in range((size + 2047) // 2048))
        pos, found = 0, None
        while pos < len(data):
            ln = data[pos]
            if ln == 0:
                pos = (pos // 2048 + 1) * 2048
                continue
            rec = data[pos:pos + ln]
            name = rec[33:33 + rec[32]].decode("latin-1").split(";")[0].upper()
            if name == part:
                found = (struct.unpack_from("<I", rec, 2)[0], struct.unpack_from("<I", rec, 10)[0])
                break
            pos += ln
        if not found:
            return None
        lba, size = found
    return lba, size


def read_file(f, lba, size):
    out = bytearray()
    for i in range((size + 2047) // 2048):
        f.seek((lba + i) * RAW + 24)
        out += f.read(2048)
    return bytes(out[:size])


def apply_diff(orig, packed):
    data = zlib.decompress(base64.b64decode(packed))
    out = bytearray(orig)
    pos = 0
    while pos < len(data):
        off, ln = struct.unpack_from("<II", data, pos)
        pos += 8
        out[off:off + ln] = data[pos:pos + ln]
        pos += ln
    return bytes(out)


def sha256(b):
    return hashlib.sha256(b).hexdigest()


def identify(tracks):
    with open(tracks[0], "rb") as f:
        for key, (name, iso, osha, osize, tsha, packed) in GAMES.items():
            loc = find_file(f, iso)
            if not loc:
                continue
            lba, size = loc
            data = read_file(f, lba, size)
            h = sha256(data)
            if h == tsha:
                raise SystemExit("Este CD de %s ja tem o patch GT2-NET." % name)
            if size != osize or h != osha:
                raise SystemExit("O %s deste CD nao e o esperado para %s (versao/regiao diferente ou modificado).\n"
                                 "O patch e para a versao USA original." % (iso, name))
            for i in range((size + 2047) // 2048):
                f.seek((lba + i) * RAW)
                raw = f.read(RAW)
                if raw[0x12] & 0x20 or bytes(fix_mode2_form1(bytearray(raw))) != raw:
                    raise SystemExit("Setores do executavel com EDC/ECC inesperado. A imagem esta em MODE2/2352 sem alteracoes?")
            return key, lba, size, data
    raise SystemExit("Este CD nao e o Gran Turismo 2 esperado. Aceito:\n  " +
                     "\n  ".join(g[0] for g in GAMES.values()))


def main():
    ap = argparse.ArgumentParser(description="GT2-NET patcher " + VERSION)
    ap.add_argument("cue", nargs="?", help="o .cue do seu CD original")
    ap.add_argument("--out", help="pasta de saida (padrao: ao lado do .cue)")
    a = ap.parse_args()
    interactive = a.cue is None

    print("GT2-NET patcher %s" % VERSION)
    cue = a.cue or input("Caminho do .cue do CD original: ").strip().strip('"')
    tracks = parse_cue(cue)
    key, lba, size, orig = identify(tracks)
    name, iso, _, _, target_sha, packed = GAMES[key]
    print("CD reconhecido: %s (%s) OK" % (name, iso))

    new = bytearray(apply_diff(orig, packed))
    with open(tracks[0], "rb") as f:
        tim = vol_read(f, TIM_PATH)
    if sha256(tim) != BANNER_PATCH["tim_sha256"]:
        raise SystemExit("A textura do menu (%s) deste CD nao e a esperada" % TIM_PATH)
    print("Montando a tela Link 2 Players / Local a partir do CD...")
    ban = build(tim, base64.b64decode(BANNER_PATCH["overrides"]))
    if sha256(ban) != BANNER_PATCH["sha256"]:
        raise SystemExit("Falha interna: as imagens do menu nao conferem")
    new[BANNER_PATCH["offset"]:BANNER_PATCH["offset"] + len(ban)] = ban
    new = bytes(new)
    if sha256(new) != target_sha:
        raise SystemExit("Falha interna: o resultado do patch nao confere")

    base = os.path.splitext(os.path.basename(cue))[0]
    out_dir = a.out or os.path.join(os.path.dirname(os.path.abspath(cue)), "%s (GT2-NET)" % base)
    if os.path.abspath(out_dir) == os.path.dirname(os.path.abspath(cue)):
        raise SystemExit("A pasta de saida precisa ser diferente da pasta do CD original")
    os.makedirs(out_dir, exist_ok=True)
    for t in tracks:
        print("Copiando", os.path.basename(t))
        shutil.copyfile(t, os.path.join(out_dir, os.path.basename(t)))
    shutil.copyfile(cue, os.path.join(out_dir, os.path.basename(cue)))

    data_track = os.path.join(out_dir, os.path.basename(tracks[0]))
    changed = 0
    with open(data_track, "r+b") as f:
        for i in range((size + 2047) // 2048):
            chunk = new[i * 2048:(i + 1) * 2048]
            if chunk == orig[i * 2048:(i + 1) * 2048]:
                continue
            chunk += bytes(2048 - len(chunk))
            f.seek((lba + i) * RAW)
            sec = bytearray(f.read(RAW))
            sec[24:24 + 2048] = chunk
            fix_mode2_form1(sec)
            f.seek((lba + i) * RAW)
            f.write(sec)
            changed += 1
        if sha256(read_file(f, lba, size)) != target_sha:
            raise SystemExit("A verificacao depois de gravar falhou")
    print("\nPronto: %s, %d setores alterados, verificado." % (name, changed))
    print("CD com patch: %s" % os.path.join(out_dir, os.path.basename(cue)))
    if interactive:
        input("\nEnter para sair...")


if __name__ == "__main__":
    try:
        main()
    except SystemExit as e:
        if e.code not in (None, 0):
            print("\nERRO:", e.code)
            if len(sys.argv) < 2:
                input("\nEnter para sair...")
            sys.exit(1)
        raise
