#!/usr/bin/env python3
"""build_patch.py ORIG_EXE OUT_EXE [-D NAME=V] : build gt2_link.c and put it into SCUS_944.55 (Arcade v1.1).
The blob stays in the EXE's zero area, on the disc. A loader in a resident function that nothing calls (8006e998) runs when an
overlay was unpacked: it reads the blob to 801da270 when the arcade menus open, and calls g2_overlay while the driver is in."""
import argparse, hashlib, os, re, struct, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); PSYQ = r"C:\psyq"
HOME, END, BLOB = 0x801DA270, 0x801DE688, 0x80034000
LOADER, LOADEND = 0x8006E998, 0x8006EAB4
CDREAD, OVLCLEAR, VSITE, VBLCB = 0x8007AAD4, 0x8005D97C, 0x8007D21C, 0x80083094
SHA1 = "23803938bf67de78dd836839e690fd66c7f10d7e"
FLUSH = 0x8008C868
PACK, PACKORG = 0x80040000, 0x80054000     # gt2_menu.c + banners: EXE sector 97 (disc: LBA 24 + 97), read by g2_overlay
jal = lambda t: 0x0C000000 | (t >> 2) & 0x3FFFFFF

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("orig"); ap.add_argument("out"); ap.add_argument("-D", dest="defs", action="append", default=[])
    a = ap.parse_args(); raw = bytearray(open(a.orig, "rb").read())
    if hashlib.sha1(raw).hexdigest() != SHA1: raise SystemExit("not the original SCUS_944.55 v1.1")
    env = dict(os.environ); b = os.path.join(PSYQ, "bin")
    env.update(PATH=b + os.pathsep + env.get("PATH", ""), PSYQ_PATH=b, COMPILER_PATH=b, LIBRARY_PATH=os.path.join(PSYQ, "lib"), C_INCLUDE_PATH=os.path.join(PSYQ, "include"))
    run = lambda c: subprocess.run(c, cwd=HERE, env=env, check=True)
    run([b + r"\ccpsx.exe", "-O2", "-G0", *["-D" + d for d in a.defs], "-c", "-o", "gt2_link.obj", "gt2_link.c"])
    run([b + r"\psylink.exe", "/p", "/m", "/c", "/q", "@gt2.lnk,gt2.bin,gt2.sym,gt2.map"])
    blob = open(os.path.join(HERE, "gt2.bin"), "rb").read(); blob += bytes(-len(blob) % 4)
    syms = {m.group(2): int(m.group(1), 16) for m in (re.match(r"\s*([0-9A-Fa-f]{8})\s+(\w+)\s*$", l) for l in open(os.path.join(HERE, "gt2.map"), encoding="latin-1")) if m}
    assert syms["_text_org"] == HOME and syms["__bss_orgend"] <= END, "driver too big: %08x" % syms["__bss_orgend"]
    run([b + r"\ccpsx.exe", "-O2", "-G0", "-c", "-o", "gt2_menu.obj", "gt2_menu.c"])
    run([b + r"\psylink.exe", "/p", "/m", "/c", "/q", "@gt2_menu.lnk,gt2_menu.bin,gt2_menu.sym,gt2_menu.map"])
    pack = open(os.path.join(HERE, "gt2_menu.bin"), "rb").read(); assert len(pack) <= 2048 and pack[:4] == b"GT2M", len(pack); nmenu = len(pack)
    pack = pack.ljust(2048, b"\0") + open(os.path.join(HERE, "..", "build", "banners.bin"), "rb").read(); assert len(pack) <= 24576
    off = lambda x: 0x800 + x - 0x80010000
    word = lambda x: struct.unpack_from("<I", raw, off(x))[0]
    put = lambda x, w: struct.pack_into("<I", raw, off(x), w)
    assert not any(raw[off(BLOB):off(BLOB) + len(blob)]) and off(BLOB) % 2048 == 0
    assert HOME + (len(blob) + 2047 & ~2047) <= END
    hi = lambda x: ((x + 0x8000) >> 16) & 0xFFFF
    assert not any(raw[off(PACK):off(PACK) + 24576]) and off(PACK) % 2048 == 0 and BLOB + len(blob) <= PACK and PACK + 24576 < 0x8005D5C0
    raw[off(PACK):off(PACK) + len(pack)] = pack
    li = lambda r, x: [0x3C000000 | r << 16 | x >> 16, 0x34000000 | r << 21 | r << 16 | x & 0xFFFF]
    A0, A1, A2, T0, T1, T2, T3 = 4, 5, 6, 8, 9, 10, 11
    code, fix, lab = [], [], {}
    def br(op, a, b, to): fix.append((len(code), to)); code.extend([op << 26 | a << 21 | b << 16, 0])
    lw = lambda r, base, o: 0x8C000000 | base << 21 | r << 16 | o
    code += [0x27BDFFE8, 0xAFBF0010, jal(OVLCLEAR), 0]
    code += li(T0, VSITE) + [lw(T0, T0, 0)] + li(T1, jal(syms["g2_vsync"])); br(4, T0, T1, "in")            # the driver is there
    code += li(T0, 0x800141D0) + [lw(T1, T0, 0), lw(T2, T0, 0x58)] + li(T3, 0x0C020E3E); br(5, T1, T3, "out")
    code += li(T3, 0x0040F809); br(5, T2, T3, "out")                                                        # not the arcade menus
    code += li(A0, HOME) + [0x24050000 | A1 << 16 | 24 + off(BLOB) // 2048, jal(CDREAD), 0x34060000 | len(blob)]
    code += li(T0, HOME) + [lw(T1, T0, 0)] + li(T2, struct.unpack_from("<I", blob)[0]); br(5, T1, T2, "out")    # another disc
    code += li(T0, HOME + len(blob)) + li(T1, syms["__bss_orgend"] + 3 & ~3)
    lab["z"] = len(code); code += [0x25080004]; fix.append((len(code), "z")); code += [5 << 26 | T0 << 21 | T1 << 16, 0xAD00FFFC]
    code += [jal(FLUSH), 0]
    lab["in"] = len(code); code += [jal(syms["g2_overlay"]), 0]
    lab["out"] = len(code); code += [0x8FBF0010, 0x27BD0018, 0x03E00008, 0]
    for i, to in fix: code[i] |= lab[to] - i - 1 & 0xFFFF
    assert LOADER + 4 * len(code) <= LOADEND and word(LOADER) == 0x27BDFFD8 and word(LOADEND - 8) == 0x03E00008
    for i, w in enumerate(code): put(LOADER + 4 * i, w)
    raw[off(BLOB):off(BLOB) + len(blob)] = blob
    assert word(0x8005DB34) == jal(OVLCLEAR) and word(VSITE) == jal(VBLCB); put(0x8005DB34, jal(LOADER))
    assert struct.unpack_from('<I', raw, 0x30)[0] == 0
    struct.pack_into('<I', raw, 0x30, 0x801FFF00)     # SYSTEM.CNF's STACK: the emulator's -exe does not read it
    open(a.out, "wb").write(raw)
    print("menu %d bytes, code %d bytes, bss ends %08x, %d free -> %s" % (nmenu, len(blob), syms["__bss_orgend"], END - syms["__bss_orgend"], a.out))
main()
