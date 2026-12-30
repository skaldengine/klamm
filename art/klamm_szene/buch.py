"""Kopf der Szene und das Buch, das ihre Einträge sammelt"""

import numpy as np

from gang.form import kammer
from gang.linie import VERSATZ, lage
from klamm import SPIEL, abstand, fluss_x, lade, spiegel
from skraw import Part, write


def f(v):
    return (
        "["
        + ", ".join(f"{a:.3f}".rstrip("0").rstrip(".") if isinstance(a, (float, np.floating)) else str(a) for a in v)
        + "]"
    )


KOPF = """# Von art/klamm_szene.py erzeugt: python art/klamm.py szene
preload = ["leute", "drache", "lindwurm", "handlaterne", "rabe", "vogel0", "vogel1", \
"vogel2", "vogel3", "segler0", "segler1", "segler2", "reiher", "reiher_l", \
"reiher_r", "m_rot", "k_dunkel", "s_ocker"]
[env]
sky = 2.3
fog = 0.0012
fog_height = 16
fog_far = 120
exposure = 1.25
contrast = 1.28
vignette = 0.2
snow_cover = 0
snowfall = 0
wind = 0.5

# Boden und Fels verwachsen: Laub kriecht hoch und liegt oben, der Fuß ist feucht
[env.contact]
reach = 0.7
creep = 0.22
dirt = 0.65
damp = 0.6
litter = 0.45

[sky]                       # Nachmittag im Juni, die Sonne steht wie auf dem alten Himmelsbild
time = 15.12
speed = 0.06                # wer lange bleibt, sieht den Abend kommen
day = 172
latitude = 47
north = 0.7
altitude = 700
sun_size = 1.0
haze = 2.5

[weather]                   # ein Schauer zieht durch: werte/klamm.toml, [[ereignis]] wetter
state = "heiter"
cloud_base = 420
cloud_top = 1900
wind_angle = 70
pace = 3
lens = 0.35
[weather.states.heiter]
base = "fair"
clouds = 0.6
wind = 2.6
[weather.states.schauer]
base = "rain"
rain = 0.85
clouds = 0.86
density = 1.9
wind = 6.5
fog = 0.0016

[camera]
pos = [-6.2, 1.9, 20]
target = [-1.5, 5.6, -30]
fov = 46

# Hinter dem Wasserfall beginnt der Berg: Dorthin kommt kein Himmelslicht
[[indoor]]
pos = [-18, 4, -80]
size = [50, 24, 62]
fade = 4

[[object]]
name = "boden"
model = "klamm"
[[object]]
name = "hero"
character = "held"
pos = [-13.4, 0, 69]
ground = true
glow = 1.0
[[object]]
name = "pfad"
model = "pfad"
[[object]]
name = "gipfel"
model = "gipfel"
rt = false

"""


FEIN = 0.12  # so klein werden die Dreiecke am Rand des Lochs, in Metern
RAND = 0.03  # so weit bleiben sie vor der Wand des Gangs
PROBE = np.array([(i / 6, j / 6, (6 - i - j) / 6) for i in range(7) for j in range(7 - i)])


def tiefe(q):
    """Abstand zum Hohlraum des Gangs, < 0 ist innen. Außerhalb seiner Umgebung 9"""
    s, u, _ = lage(q[:, 0], q[:, 2])
    d, nah = np.full(len(q), 9.0), (s > -0.6) & (np.abs(u) < 8) & (q[:, 1] < 16)
    if nah.any():
        d[nah] = kammer(q[nah].astype("f4"))[0]
    return d


def stutze(E, T, M, welt):
    """Große Dreiecke, deren Mitte draußen liegt, können trotzdem in den Gang ragen: Sie werden geviertelt, bis nur noch
    der Teil fehlt, der stört. E: Ecken mit allen Werten, die Lage zuerst. welt: Lage im Modell -> Lage im Gang"""
    fertig, stoff = [T], [M]
    while len(T):
        q = welt(E[:, :3])[T]
        gross = np.linalg.norm(q - q.mean(1, keepdims=True), axis=2).max(1)
        nah = np.where(tiefe(q.mean(1)) < gross + 0.5)[0]
        p = np.einsum("bk,tkc->tbc", PROBE, q[nah]).reshape(-1, 3)
        faul = nah[tiefe(p).reshape(len(nah), -1).min(1) < RAND]
        bleibt = np.ones(len(T), bool)
        bleibt[faul] = False
        fertig[-1], stoff[-1] = T[bleibt], M[bleibt]
        teilen = faul[gross[faul] > FEIN]
        a, b, c = T[teilen].T
        n, k = len(teilen), len(E)
        E = np.concatenate([E, (E[a] + E[b]) / 2, (E[b] + E[c]) / 2, (E[c] + E[a]) / 2])
        ab, bc, ca = (np.arange(k + i * n, k + i * n + n) for i in range(3))
        T = np.concatenate([np.stack(v, 1) for v in ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca))])
        M = np.tile(M[teilen], 4)
        fertig.append(T)
        stoff.append(M)
    return E, np.concatenate(fertig), np.concatenate(stoff)


# So viele Einträge der alten Grotte standen einmal davor. Ohne sie wüchse das ganze Tal anders
SAAT = 40


class Buch:
    """Sammelt die Einträge der Szene als TOML"""

    def __init__(self):
        self.T = []
        self.geschnitten = {}

    def frei(self, model, pos, yaw, scale, nick, roll):
        """Ragt ein Klippenscan in den Gang hinter dem Fall, kommt eine Fassung mit Loch zum Einsatz"""
        if not -115 < pos[2] < -30 or not -50 < pos[0] < 20:
            return model
        P, N, U, C, Tr, M, mats = lade(model)
        a, b, c = np.radians([yaw, nick, roll])
        Ry = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
        Rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]])
        Rz = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]])

        def welt(p):
            return p * scale @ (Ry @ Rx @ Rz).T + np.array(pos, float) + VERSATZ

        weg = tiefe(welt(P[Tr].mean(1))) < 0.12
        if not weg.any():
            return model
        name = f"loch{len(self.geschnitten)}"
        self.geschnitten[name] = model
        E, T, M = stutze(np.concatenate([P, N, U, C], 1), Tr[~weg], M[~weg], welt)
        P, N, U, C = np.split(E, np.cumsum([3, 3, U.shape[1]]), 1)
        teile = []
        for j, mat in enumerate(mats):
            t = T[M == j]
            if len(t):
                v, i = np.unique(t, return_inverse=True)
                teile.append(Part(mat, P[v], N[v], i.reshape(-1, 3), U[v], C[v]))
        write(SPIEL + f"models/{name}.skraw", teile)
        print(name, model, int(weg.sum()), flush=True)
        return name

    def ding(self, model, pos, yaw=0.0, scale=1.0, nick=0.0, roll=0.0, **k):
        if "fels" in k.get("tags", ""):
            model = self.frei(model, pos, yaw, scale, nick, roll)
            # Wo der Spieler hinkommt, halten die Felsen Kamera und Funken auf
            if abs(pos[0]) < 34 and -72 < pos[2] < 96:
                k = dict(k, collider='{ shape = "mesh" }')
        self.T.append(
            '[[object]]\nmodel = "%s"\npos = %s\nrot = %s\nscale = %.3f\n'
            % (model, f([float(a) for a in pos]), f([float(yaw) % 360, float(nick), float(roll)]), scale)
            + "".join(f"{a} = {b}\n" for a, b in k.items())
        )

    def wand(self, model, seite, z, scale, y=-1.2, tief=1.5, dreh=0.0, **k):
        """An die Talwand stellen. Die Scans blicken nach −z"""
        x0 = float(fluss_x(z))
        xs = x0 + seite * np.arange(4, 30, 0.1)
        x = xs[np.argmax(abstand(xs, np.full_like(xs, z))[0] > tief)]
        self.ding(model, (x, float(spiegel(z)) + y, z), (270 if seite < 0 else 90) + dreh, scale, tags='["fels"]', **k)

    def streu(self, models, count, **k):
        self.T.append(
            "[[scatter]]\nmodels = "
            + str(list(models)).replace("'", '"')
            + f"\ncount = {count}\nseed = {len(self.T) + SAAT}\n"
            + "".join(f"{a} = {b}\n" for a, b in k.items())
        )
