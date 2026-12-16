"""Erzeugt eine synthetische E57-Testdatei (Raum mit Stuetze/Tisch, 3 TLS-Standorte).

Absichtlich verschiedene Feldkodierungen, um den Leser zu testen:
  Scan 1: ScaledInteger-Koordinaten, Float-Intensitaet
  Scan 2: ScaledInteger-Koordinaten, ScaledInteger-Intensitaet
  Scan 3: Float(double)-Koordinaten, Integer-Intensitaet, Pose mit +2 cm Registrierungsfehler
Aufruf: python make_test_e57.py out.e57 [azimutschritte] [elevationsschritte]
"""
import math, random, struct, sys, uuid

random.seed(1)
OUT = sys.argv[1] if len(sys.argv) > 1 else "test.e57"
NAZ = int(sys.argv[2]) if len(sys.argv) > 2 else 900
NEL = int(sys.argv[3]) if len(sys.argv) > 3 else 450

ROOM = ((0, 0, 0), (20, 12, 4))
OBST = [((9, 5, 0), (10, 6, 4)), ((4, 2, 0), (6, 3, 0.8)), ((14, 8, 0), (16.5, 8.4, 2.2))]
ORIGIN = (452310.0, 5411820.0, 312.0)  # grosse Koordinaten (UTM-artig) zum Test der Praezision


def box_exit(o, d, lo, hi):
    t = 1e9
    for a in range(3):
        if d[a] > 1e-12:
            t = min(t, (hi[a] - o[a]) / d[a])
        elif d[a] < -1e-12:
            t = min(t, (lo[a] - o[a]) / d[a])
    return t


def box_entry(o, d, lo, hi):
    t0, t1 = -1e9, 1e9
    for a in range(3):
        if abs(d[a]) < 1e-12:
            if o[a] < lo[a] or o[a] > hi[a]:
                return None
            continue
        ta, tb = (lo[a] - o[a]) / d[a], (hi[a] - o[a]) / d[a]
        if ta > tb:
            ta, tb = tb, ta
        t0, t1 = max(t0, ta), min(t1, tb)
    if t0 > t1 or t1 < 0:
        return None
    return t0 if t0 > 0 else None


def color_at(p):
    x, y, z = p
    if z < 0.001:  # Boden: Fliesen
        c = 170 if (int(x / 0.6) + int(y / 0.6)) % 2 else 120
        return (c, c - 10, c - 25)
    if z > 3.999:
        return (235, 235, 230)
    stripe = 1 if int(z / 0.5) % 2 else 0
    if abs(y) < 0.001 or abs(y - 12) < 0.001:
        return (200, 90 + 60 * stripe, 70)
    if abs(x) < 0.001 or abs(x - 20) < 0.001:
        return (80, 120, 190 + 40 * stripe)
    return (90 + 80 * stripe, 160, 90)


def scan(station, yaw):
    pts = []
    cy, sy = math.cos(yaw), math.sin(yaw)
    for j in range(NEL):
        el = math.radians(-60 + 150 * j / (NEL - 1))
        ce, se = math.cos(el), math.sin(el)
        for i in range(NAZ):
            az = 2 * math.pi * i / NAZ
            dl = (ce * math.cos(az), ce * math.sin(az), se)  # lokale Richtung
            d = (cy * dl[0] - sy * dl[1], sy * dl[0] + cy * dl[1], dl[2])
            t = box_exit(station, d, *ROOM)
            for lo, hi in OBST:
                te = box_entry(station, d, lo, hi)
                if te is not None and te < t:
                    t = te
            if t > 60:
                continue
            hit = tuple(station[a] + d[a] * t for a in range(3))
            r = t + random.gauss(0, 0.0015)
            inval = 2 if random.random() < 0.001 else 0
            loc = (dl[0] * r, dl[1] * r, dl[2] * r)
            inten = max(0.05, min(1.0, 1.0 - t / 30 + random.gauss(0, 0.03)))
            pts.append((loc, color_at(hit), inten, j, i, inval))
    return pts


def quat_yaw(yaw):
    return (math.cos(yaw / 2), 0.0, 0.0, math.sin(yaw / 2))


# ---------- Bitpacking ----------
def pack_bits(values, bits):
    out = bytearray()
    acc, n = 0, 0
    for v in values:
        acc |= (v & ((1 << bits) - 1)) << n
        n += bits
        while n >= 8:
            out.append(acc & 255)
            acc >>= 8
            n -= 8
    if n:
        out.append(acc & 255)
    return bytes(out)


def nbits(mn, mx):
    r = mx - mn
    return 0 if r == 0 else r.bit_length()


def encode_scan(pts, kind):
    """Liefert (prototyp_xml, [bytestreams])."""
    fields, streams = [], []
    xs = [p[0][0] for p in pts]; ys = [p[0][1] for p in pts]; zs = [p[0][2] for p in pts]
    if kind in (1, 2):
        sc = 0.0001
        for name, arr in (("cartesianX", xs), ("cartesianY", ys), ("cartesianZ", zs)):
            q = [round(v / sc) for v in arr]
            mn, mx = min(q) - 5, max(q) + 5
            fields.append(f'<{name} type="ScaledInteger" minimum="{mn}" maximum="{mx}" scale="{sc}" offset="0"/>')
            streams.append(pack_bits([v - mn for v in q], nbits(mn, mx)))
    else:
        for name, arr in (("cartesianX", xs), ("cartesianY", ys), ("cartesianZ", zs)):
            fields.append(f'<{name} type="Float" precision="double" minimum="-1000" maximum="1000"/>')
            streams.append(b"".join(struct.pack("<d", v) for v in arr))
    fields.append('<cartesianInvalidState type="Integer" minimum="0" maximum="2"/>')
    streams.append(pack_bits([p[5] for p in pts], 2))
    for k, name in enumerate(("colorRed", "colorGreen", "colorBlue")):
        fields.append(f'<{name} type="Integer" minimum="0" maximum="255"/>')
        streams.append(pack_bits([max(0, min(255, p[1][k])) for p in pts], 8))
    if kind == 1:
        fields.append('<intensity type="Float" precision="single" minimum="0" maximum="1"/>')
        streams.append(b"".join(struct.pack("<f", p[2]) for p in pts))
    elif kind == 2:
        fields.append('<intensity type="ScaledInteger" minimum="0" maximum="4095" scale="0.000244140625" offset="0"/>')
        streams.append(pack_bits([round(p[2] * 4095) for p in pts], 12))
    else:
        fields.append('<intensity type="Integer" minimum="0" maximum="2047"/>')
        streams.append(pack_bits([round(p[2] * 2047) for p in pts], 11))
    fields.append(f'<rowIndex type="Integer" minimum="0" maximum="{NEL - 1}"/>')
    streams.append(pack_bits([p[3] for p in pts], nbits(0, NEL - 1)))
    fields.append(f'<columnIndex type="Integer" minimum="0" maximum="{NAZ - 1}"/>')
    streams.append(pack_bits([p[4] for p in pts], nbits(0, NAZ - 1)))
    return "".join(fields), streams


def build_section(streams, sect_logical_start):
    """CompressedVector-Binaersektion; Pakete <= ~60KB, Streams auf Pakete verteilt."""
    total = sum(len(s) for s in streams)
    npk = max(1, math.ceil(total / 48000))
    pos = [0] * len(streams)
    packets = bytearray()
    for k in range(npk):
        bufs = []
        for i, s in enumerate(streams):
            end = len(s) if k == npk - 1 else min(len(s), round(len(s) * (k + 1) / npk))
            bufs.append(s[pos[i]:end]); pos[i] = end
        hdr_len = 6 + 2 * len(bufs)
        body = b"".join(bufs)
        L = hdr_len + len(body)
        L += (-L) % 4
        pk = bytearray(struct.pack("<BBHH", 1, 0, L - 1, len(bufs)))
        for b in bufs:
            pk += struct.pack("<H", len(b))
        pk += body
        pk += b"\0" * (L - len(pk))
        packets += pk
    return packets


def log2phys(l):
    return (l // 1020) * 1024 + l % 1020


# CRC32C (Castagnoli)
_T = []
for n in range(256):
    c = n
    for _ in range(8):
        c = (c >> 1) ^ 0x82F63B78 if c & 1 else c >> 1
    _T.append(c)


def crc32c(b):
    c = 0xFFFFFFFF
    for x in b:
        c = _T[(c ^ x) & 255] ^ (c >> 8)
    return c ^ 0xFFFFFFFF


def main():
    stations = [((5.0, 6.0, 1.5), 0.0, 1, (0, 0, 0)),
                ((15.0, 6.0, 1.6), 0.7, 2, (0, 0, 0)),
                ((10.0, 9.5, 1.4), -1.2, 3, (0.02, 0.0, 0.0))]  # Scan 3: 2 cm Fehler in der Pose
    logical = bytearray(48)
    scans_xml = []
    for idx, (st, yaw, kind, err) in enumerate(stations):
        pts = scan(st, yaw)
        print(f"Scan {idx + 1}: {len(pts)} Punkte", flush=True)
        proto, streams = encode_scan(pts, kind)
        while len(logical) % 4:
            logical.append(0)
        sect_start = len(logical)
        packets = build_section(streams, sect_start)
        data_start = sect_start + 32
        sect_len = 32 + len(packets)
        logical += struct.pack("<B7xQQQ", 1, sect_len, log2phys(data_start), 0)
        logical += packets
        q = quat_yaw(yaw)
        tr = tuple(ORIGIN[a] + st[a] + err[a] for a in range(3))
        xs = [p[0][0] for p in pts]; ys = [p[0][1] for p in pts]; zs = [p[0][2] for p in pts]
        scans_xml.append(f"""<vectorChild type="Structure">
<guid type="String"><![CDATA[{{{uuid.uuid4()}}}]]></guid>
<name type="String"><![CDATA[Station_{idx + 1:03d}]]></name>
<description type="String"><![CDATA[synthetischer Testscan]]></description>
<pose type="Structure"><rotation type="Structure"><w type="Float">{q[0]!r}</w><x type="Float">{q[1]!r}</x><y type="Float">{q[2]!r}</y><z type="Float">{q[3]!r}</z></rotation>
<translation type="Structure"><x type="Float">{tr[0]!r}</x><y type="Float">{tr[1]!r}</y><z type="Float">{tr[2]!r}</z></translation></pose>
<cartesianBounds type="Structure"><xMinimum type="Float">{min(xs)!r}</xMinimum><xMaximum type="Float">{max(xs)!r}</xMaximum><yMinimum type="Float">{min(ys)!r}</yMinimum><yMaximum type="Float">{max(ys)!r}</yMaximum><zMinimum type="Float">{min(zs)!r}</zMinimum><zMaximum type="Float">{max(zs)!r}</zMaximum></cartesianBounds>
<indexBounds type="Structure"><rowMinimum type="Integer">0</rowMinimum><rowMaximum type="Integer">{NEL - 1}</rowMaximum><columnMinimum type="Integer">0</columnMinimum><columnMaximum type="Integer">{NAZ - 1}</columnMaximum></indexBounds>
<colorLimits type="Structure"><colorRedMinimum type="Integer">0</colorRedMinimum><colorRedMaximum type="Integer">255</colorRedMaximum><colorGreenMinimum type="Integer">0</colorGreenMinimum><colorGreenMaximum type="Integer">255</colorGreenMaximum><colorBlueMinimum type="Integer">0</colorBlueMinimum><colorBlueMaximum type="Integer">255</colorBlueMaximum></colorLimits>
<points type="CompressedVector" fileOffset="{log2phys(sect_start)}" recordCount="{len(pts)}"><prototype type="Structure">{proto}</prototype><codecs type="Vector" allowHeterogeneousChildren="1"></codecs></points>
</vectorChild>""")
    while len(logical) % 4:
        logical.append(0)
    xml_start = len(logical)
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<e57Root type="Structure" xmlns="http://www.astm.org/COMMIT/E57/2010-e57-v1.0">
<formatName type="String"><![CDATA[ASTM E57 3D Imaging Data File]]></formatName>
<guid type="String"><![CDATA[{{{uuid.uuid4()}}}]]></guid>
<versionMajor type="Integer">1</versionMajor><versionMinor type="Integer">0</versionMinor>
<coordinateMetadata type="String"><![CDATA[EPSG:25832 (Test)]]></coordinateMetadata>
<data3D type="Vector" allowHeterogeneousChildren="1">{''.join(scans_xml)}</data3D>
<images2D type="Vector" allowHeterogeneousChildren="1"></images2D>
</e57Root>""".encode("utf-8")
    logical += xml
    while len(logical) % 1020:
        logical.append(0)
    phys_len = len(logical) // 1020 * 1024
    struct.pack_into("<8sIIQQQQ", logical, 0, b"ASTM-E57", 1, 0, phys_len, log2phys(xml_start), len(xml), 1024)
    with open(OUT, "wb") as f:
        for p in range(0, len(logical), 1020):
            page = bytes(logical[p:p + 1020])
            f.write(page + struct.pack(">I", crc32c(page)))
    print(f"geschrieben: {OUT} ({phys_len / 1e6:.1f} MB)")


main()
