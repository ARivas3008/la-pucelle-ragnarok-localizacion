"""P32I: read-only authenticated search for opening-card TXP copies."""
import argparse
import hashlib
import json
import mmap
import struct
from pathlib import Path

JP = "304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1"
EN = "4360707b251a0f7776a222512926f1f58fb47bda0060b667168de8a1e122e9f5"
HEADERS = {
    "jp_4bpp": bytes.fromhex("e001aa00100000001000010000000100"),
    "en_8bpp": bytes.fromhex("e001aa00000100000001010001000100"),
}
EXPECTED = {f"at{i:02d}.txp" for i in (*range(1, 13), *range(15, 19))}
BG = "PSP_GAME/USRDIR/BGPACK.DAT"
START = "PSP_GAME/USRDIR/START_JP.LZS"

def need(ok, message):
    if not ok:
        raise ValueError(message)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def records(m):
    p = m[32768:34816]
    need(p[:7] == b"\x01CD001\x01", "invalid ISO9660")
    out = {}
    def walk(lba, size, prefix="", depth=0):
        need(depth < 16 and lba * 2048 + size <= len(m), "directory bounds")
        d = m[lba*2048:lba*2048+size]
        i = 0
        while i < len(d):
            n = d[i]
            if not n:
                i = (i//2048+1)*2048
                continue
            need(n >= 34 and i+n <= len(d), "directory record")
            r = d[i:i+n]
            i += n
            name = r[33:33+r[32]]
            if name in (b"\0", b"\1"):
                continue
            name = prefix + name.decode("ascii").split(";")[0]
            a, b = struct.unpack_from("<I", r, 2)[0], struct.unpack_from("<I", r, 10)[0]
            need(a == struct.unpack_from(">I", r, 6)[0] and b == struct.unpack_from(">I", r, 14)[0], "dual endian")
            need(a*2048+b <= len(m), "extent bounds")
            if r[25] & 2:
                walk(a, b, name+"/", depth+1)
            else:
                need(name not in out, "duplicate ISO path")
                out[name] = (a*2048, b)
    walk(struct.unpack_from("<I", p, 158)[0], struct.unpack_from("<I", p, 166)[0])
    return out

def nis(raw):
    need(raw[:8] == b"NISPACK\0", "NISPACK")
    e = ">" if struct.unpack_from("<I", raw, 8)[0] else "<"
    n = struct.unpack_from(e+"I", raw, 12)[0]
    need(0 < n < 100000 and 16+44*n <= len(raw), "NISPACK count")
    out = {}
    for i in range(n):
        name, off, size, _ = struct.unpack_from(e+"32sIII", raw, 16+44*i)
        name = name.split(b"\0")[0].decode("cp932")
        need(name not in out and 16+44*n <= off and off+size <= len(raw), "NISPACK extent")
        out[name] = (off, size)
    return out

def decode(b):
    sig, n, sz, marker = struct.unpack_from("<4sIIB", b)
    need(sig == b"dat\0" and sz+4 == len(b) and n <= 128*1024*1024, "LZS header")
    out = bytearray()
    i = 16
    while i < len(b):
        c = b[i]
        i += 1
        if c != marker:
            out.append(c)
        else:
            need(i < len(b), "LZS escape")
            d = b[i]
            i += 1
            if d == marker:
                out.append(marker)
            else:
                need(i < len(b), "LZS length")
                d -= d > marker
                k = b[i]
                i += 1
                need(0 < d <= len(out) and len(out)+k <= n, "LZS reference")
                if k <= d:
                    out.extend(out[len(out)-d:len(out)-d+k])
                else:
                    for _ in range(k):
                        out.append(out[-d])
        need(len(out) <= n, "LZS overflow")
    need(len(out) == n, "LZS size")
    return bytes(out)

def find_all(blob, pattern):
    hits = []
    pos = 0
    while True:
        pos = blob.find(pattern, pos)
        if pos < 0:
            return hits
        hits.append(pos)
        pos += 1

def inspect(path, expected, label):
    with path.open("rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
        need(sha(m) == expected, "unexpected ISO hash: "+str(path))
        rr = records(m)
        off, size = rr[BG]
        bg = m[off:off+size]
        ix = nis(bg)
        names = {n for n in ix if n.startswith("at") and n.endswith(".txp")}
        need(names == EXPECTED, "opening card set")
        cards = {}
        for name in sorted(names):
            a, b = ix[name]
            t = bg[a:a+b]
            need(t[:16] == HEADERS[label] and b == (40880 if label == "jp_4bpp" else 82640), "card format "+name)
            cards[name] = {"offset_iso": off+a, "size": b, "sha256": sha(t)}
        a, b = rr[START]
        expanded = decode(m[a:a+b])
        matches = {}
        for key, pat in HEADERS.items():
            hits = find_all(m, pat)
            matches[key] = {
                "raw_iso_hits": hits,
                "outside_known_cards": sorted(set(hits)-{x["offset_iso"] for x in cards.values()}),
                "expanded_start_hits": find_all(expanded, pat),
            }
        return {"sha256": expected, "iso_size": len(m), "iso_files": len(rr),
                "bgpack_members": len(ix), "start_expanded_size": len(expanded),
                "cards": cards, "matches": matches}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("jp", type=Path)
    p.add_argument("en", type=Path)
    a = p.parse_args()
    print(json.dumps({"jp": inspect(a.jp, JP, "jp_4bpp"),
                      "en": inspect(a.en, EN, "en_8bpp"),
                      "scope": "exact 16-byte signatures, raw ISOs and expanded START only; no claim about unknown formats"},
                     indent=2))

if __name__ == "__main__":
    main()
