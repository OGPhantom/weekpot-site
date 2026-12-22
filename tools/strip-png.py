"""Keep only IHDR, PLTE, tRNS, IDAT and IEND in PNGs: sips writes gAMA / cHRM / iCCP chunks that make Chrome
draw the icon darker than the app shows it (OnDuty, 29 Nov 2026). Usage: python3 -I tools/strip-png.py img/*.png"""
import struct, sys, zlib

KEEP = {b"IHDR", b"PLTE", b"tRNS", b"IDAT", b"IEND"}
for name in sys.argv[1:]:
    data = open(name, "rb").read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", name
    out, i, dropped = [data[:8]], 8, []
    while i < len(data):
        n, kind = struct.unpack(">I4s", data[i:i + 8])
        chunk = data[i:i + 12 + n]
        (out.append(chunk) if kind in KEEP else dropped.append(kind.decode()))
        i += 12 + n
    open(name, "wb").write(b"".join(out))
    print(name, "dropped", dropped or "nothing")
