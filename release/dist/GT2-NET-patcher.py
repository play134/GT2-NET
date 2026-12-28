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

VERSION = "v0.9.1"
# jogo -> (nome, executavel no CD, sha256 do original, tamanho, sha256 do resultado, diff comprimido)
GAMES = {
    "gt2": ("Gran Turismo 2 (Arcade Mode, USA, SCUS-94455 v1.1)", "SCUS_944.55", "43ebc26665d088ad87af1aea67c7f359a6c0a9ed9809d1f143e268b350ad69cc", 628736, "c284fa5fcbc29f177e15f67f8c8074b0ee2a0335da67bcff305bef14041310be",
        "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"
        "zyXKzDPy6MP/Bwpa9LE="),
}
# imagens da tela Link 2 Players / Local: o fundo sai do CD do jogador (GT2.VOL), o release leva so o texto
BANNER_PATCH = {'offset': 200704, 'sha256': 'd7124e6500a0cf33cd400e27e1e99da883ce3c6bea332f540e2a6d1f8fba69bb', 'tim_sha256': 'e2eb2abb8cfad98e3a0241429940454088f20ff9e21866e32b3cc5f48906d81b', 'overrides': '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'}
# executaveis de versoes anteriores do patch (versao -> sha256), para avisar quem tem uma imagem antiga
OLD_VERSIONS = {'v0.9': '1deedde12b3e29f2bdc88c5dc8c498af169150d178120c77c4e8832e3e677957'}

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
            for ver, osha2 in OLD_VERSIONS.items():
                if h == osha2:
                    raise SystemExit("Este CD tem o patch GT2-NET %s, uma versao anterior.\n"
                                     "Aplique esta versao no CD ORIGINAL (sem patch), nao em cima da antiga." % ver)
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
