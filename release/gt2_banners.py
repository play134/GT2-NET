# gt2_banners.py - fundo dos banners da tela Link 2 Players / Local, calculado a partir do CD do jogador.
# Mesma conta de tools/banners.py, mas lendo arcade/arc_panels_uk.tim do GT2.VOL em vez de uma copia da VRAM.
# O release leva so o que e do patch: os pixels do texto e da sombra (OVERRIDES) e a paleta nova (TAIL).
import struct
import zlib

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
