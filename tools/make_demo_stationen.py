"""Demo-E57 mit 8 TLS-Standorten in einer Halle (40 x 16 x 5 m, zwei Innenwaende mit Tueren).

Eingebaute Fehler zum Pruefen (Stufe 3/4):
  Station_003: Geisterpunkte (Person laeuft durchs Bild, nur in diesem Scan)
  Station_005: Registrierungsfehler 3 cm / 2 cm / 0,5 cm und 0,2 Grad Gierwinkel
  Station_008: Neigung 1 Grad (Kompensator), erzeugt Doppelwaende
Alle Scans: Rauschen steigt mit der Entfernung, ab 25 m Ausreisser (Radius-Zuschnitt).
Aufruf (venv mit pye57/numpy): python make_demo_stationen.py out.e57 [azimut] [elevation]
"""
import math, sys
import numpy as np
import pye57

OUT = sys.argv[1] if len(sys.argv) > 1 else "demo_stationen.e57"
NAZ = int(sys.argv[2]) if len(sys.argv) > 2 else 1800
NEL = int(sys.argv[3]) if len(sys.argv) > 3 else 900
rng = np.random.default_rng(7)
ORIGIN = np.array([452310.0, 5411820.0, 312.0])

HALL = (np.array([0, 0, 0.]), np.array([40, 16, 5.]))
T = 0.24
OBST = [  # Innenwaende mit Tueroeffnungen, Stuetzen, Tische, Regal
    ((14, 0, 0), (14 + T, 7, 5)), ((14, 9, 0), (14 + T, 16, 5)), ((14, 7, 2.2), (14 + T, 9, 5)),
    ((28, 0, 0), (28 + T, 3, 5)), ((28, 5, 0), (28 + T, 16, 5)), ((28, 3, 2.2), (28 + T, 5, 5)),
    ((7, 7.8, 0), (7.4, 8.2, 5)), ((21, 3.8, 0), (21.4, 4.2, 5)), ((21, 11.8, 0), (21.4, 12.2, 5)), ((35, 7.8, 0), (35.4, 8.2, 5)),
    ((3, 9, 0), (5, 10, 0.75)), ((17, 1, 0), (19.5, 1.6, 2.0)), ((31, 12, 0), (33, 13.2, 0.9)), ((38.5, 6, 0), (39.6, 10, 2.4)),
]
# (Standort, Gierwinkel, Fehler Translation, Fehler Gier [Grad], Neigung [Grad], Geist)
ST = [((4, 4, 1.5), 0.0, (0, 0, 0), 0, 0, False),
      ((9, 12, 1.6), 0.5, (0, 0, 0), 0, 0, False),
      ((19, 8, 1.5), -0.3, (0, 0, 0), 0, 0, True),
      ((24, 4, 1.55), 1.1, (0, 0, 0), 0, 0, False),
      ((24, 12.5, 1.5), 2.0, (0.03, -0.02, 0.005), 0.2, 0, False),
      ((32, 8, 1.6), 0.0, (0, 0, 0), 0, 0, False),
      ((37, 3, 1.5), -0.8, (0, 0, 0), 0, 0, False),
      ((36.5, 13, 1.5), 0.4, (0, 0, 0), 0, 1.0, False)]


def rotz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])


def rotx(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def slabs(o, d, lo, hi):
    inv = 1.0 / np.where(np.abs(d) < 1e-12, 1e-12, d)
    ta, tb = (lo - o) * inv, (hi - o) * inv
    return np.minimum(ta, tb).max(1), np.maximum(ta, tb).min(1)


def color(p, hit_id):
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    c = np.zeros((len(p), 3))
    stripe = (np.floor(z / 0.5) % 2)[:, None]
    c[:] = np.array([200, 190, 175]) - 25 * stripe
    floor = z < 0.002
    tile = ((np.floor(x / 0.6) + np.floor(y / 0.6)) % 2)[:, None]
    c[floor] = (np.array([120, 112, 95]) + 50 * tile)[floor]
    c[z > 4.998] = (235, 235, 230)
    obs = hit_id >= 0
    c[obs] = np.array([[90, 120, 180], [170, 80, 60], [80, 150, 90], [190, 160, 70]])[hit_id[obs] % 4]
    c[hit_id == 99] = (40, 40, 45)
    return np.clip(c + rng.normal(0, 4, c.shape), 0, 255).astype(np.uint8)


def scan(idx):
    st, yaw, terr, yerr, tilt, ghost = ST[idx]
    st = np.array(st, float)
    az = np.linspace(0, 2 * math.pi, NAZ, endpoint=False)
    el = np.radians(np.linspace(-60, 90, NEL))
    A, E = np.meshgrid(az, el)
    dl = np.stack([np.cos(E) * np.cos(A), np.cos(E) * np.sin(A), np.sin(E)], -1).reshape(-1, 3)
    R_true = rotz(yaw) @ rotx(math.radians(tilt))
    d = dl @ R_true.T
    o = np.broadcast_to(st, d.shape)
    _, t = slabs(o, d, *HALL)
    hid = np.full(len(d), -1)
    for k, (lo, hi) in enumerate(OBST):
        t0, t1 = slabs(o, d, np.array(lo, float), np.array(hi, float))
        m = (t0 <= t1) & (t0 > 0) & (t0 < t)
        t[m] = t0[m]; hid[m] = k
    if ghost:  # Person als senkrechter Zylinder r = 0,25 m, Hoehe 1,8 m
        c = np.array([21.0, 9.5]); r = 0.25
        oc = st[:2] - c; a = (d[:, :2] ** 2).sum(1); b = 2 * (d[:, :2] * oc).sum(1); cc = (oc ** 2).sum() - r * r
        disc = b * b - 4 * a * cc
        tc = np.where(disc > 0, (-b - np.sqrt(np.maximum(disc, 0))) / (2 * a + 1e-12), np.inf)
        zc = st[2] + d[:, 2] * tc
        m = (tc > 0) & (tc < t) & (zc > 0) & (zc < 1.8)
        t[m] = tc[m]; hid[m] = 99
    keep = (t < 60) & (rng.random(len(t)) > np.clip((t - 30) / 30, 0, 0.9))  # Ausfall in grosser Entfernung
    t, d, dl, hid = t[keep], d[keep], dl[keep], hid[keep]
    hit = st + d * t[:, None]
    sig = 0.0008 + 0.00008 * t
    rr = t + rng.normal(0, 1, len(t)) * sig
    far = (t > 25) & (rng.random(len(t)) < 0.004 * (t - 25))  # Ausreisser (Mischpixel) mit der Entfernung
    rr[far] += rng.uniform(-0.6, 0.6, far.sum())
    loc = dl * rr[:, None]  # lokal: echte Messgeometrie des Scanners (inkl. Neigung)
    inten = np.clip(0.85 - t / 70 + rng.normal(0, 0.03, len(t)), 0.02, 1)
    col = color(hit, hid)
    # Geschriebene Pose: Soll-Pose + eingebauter Fehler (Neigung bleibt unberuecksichtigt)
    yaw_w = yaw + math.radians(yerr)
    q = (math.cos(yaw_w / 2), 0.0, 0.0, math.sin(yaw_w / 2))
    tr = ORIGIN + st + np.array(terr)
    data = {"cartesianX": loc[:, 0], "cartesianY": loc[:, 1], "cartesianZ": loc[:, 2],
            "intensity": inten.astype(np.float32),
            "colorRed": col[:, 0], "colorGreen": col[:, 1], "colorBlue": col[:, 2]}
    return data, q, tr


def main():
    e = pye57.E57(OUT, mode="w")
    for i in range(len(ST)):
        data, q, tr = scan(i)
        print(f"Station_{i + 1:03d}: {len(data['cartesianX'])} Punkte", flush=True)
        e.write_scan_raw(data, name=f"Station_{i + 1:03d}", rotation=np.array(q), translation=tr)
    e.close()
    print("geschrieben:", OUT)


main()
