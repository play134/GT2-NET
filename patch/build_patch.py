#!/usr/bin/env python3
"""build_patch.py ORIG_EXE OUT_EXE [-D NAME=V] : build gt2_link.c and put it into SCUS_944.55 (Arcade v1.1).
Blob in the EXE's zero area; a stub in front of the first boot call copies it to 801da270 (crt0 has cleared it)."""
import argparse, hashlib, os, re, struct, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); PSYQ = r"C:\psyq"
HOME, END, STUB, BLOB = 0x801DA270, 0x801DE688, 0x80034000, 0x80034100
SHA1 = "23803938bf67de78dd836839e690fd66c7f10d7e"
BOOT, FLUSH = 0x80010E14, 0x8008C868
PACK, PACKORG = 0x80040000, 0x80054000     # gt2_menu.c + banners: EXE sector 97 (disc: LBA 24 + 97), read by g2_overlay
SITES = {0x8007D21C: (0x80083094, "g2_vsync"), 0x8005DB34: (0x8005D97C, "g2_overlay")}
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
    assert not any(raw[off(STUB):off(BLOB) + len(blob)]) and BLOB + len(blob) < 0x8005D5C0
    hi = lambda x: ((x + 0x8000) >> 16) & 0xFFFF
    assert not any(raw[off(PACK):off(PACK) + 24576]) and off(PACK) % 2048 == 0 and BLOB + len(blob) <= PACK and PACK + 24576 < 0x8005D5C0
    raw[off(PACK):off(PACK) + len(pack)] = pack
    e = BLOB + len(blob)
    stub = [0x3C080000 | hi(BLOB), 0x25080000 | BLOB & 0xFFFF,        # t0 = blob
            0x3C090000 | hi(HOME), 0x25290000 | HOME & 0xFFFF,        # t1 = home
            0x3C0A0000 | hi(e), 0x254A0000 | e & 0xFFFF,              # t2 = end
            0x8D0B0000, 0x25080004, 0xAD2B0000, 0x150AFFFC, 0x25290004,   # copy loop
            0x27BDFFE8, 0xAFBF0010, jal(FLUSH), 0, 0x8FBF0010, 0x27BD0018,
            0x08000000 | (BOOT >> 2) & 0x3FFFFFF, 0]
    for i, w in enumerate(stub): put(STUB + 4 * i, w)
    raw[off(BLOB):off(BLOB) + len(blob)] = blob
    assert word(0x8005D6B0) == jal(BOOT); put(0x8005D6B0, jal(STUB))
    for s, (o, n) in SITES.items():
        assert word(s) == jal(o), hex(s); put(s, jal(syms[n]))
    assert struct.unpack_from('<I', raw, 0x30)[0] == 0
    struct.pack_into('<I', raw, 0x30, 0x801FFF00)     # SYSTEM.CNF's STACK: the emulator's -exe does not read it
    open(a.out, "wb").write(raw)
    print("menu %d bytes, code %d bytes, bss ends %08x, %d free -> %s" % (nmenu, len(blob), syms["__bss_orgend"], END - syms["__bss_orgend"], a.out))
main()
