"""Materials of the city set (textures: tools/make_city_textures.py and the plain ones of tools/make_medieval_textures.py)."""
from tools.meshkit import *   # noqa
from tools.meshkit import mat, MATS, TEX

C = "/assets/textures/city/"


def M(name, color, tex=None, tile=4, n=True, **k):
    """a material with a city texture (and its normal map)"""
    mat(name, color, tex=C + tex + ".jpg" if tex else None, normal="../city/" + tex + "_n.jpg" if tex and n else None, tile=tile, **k)


def O(name, color, tex, tile=4, **k):
    """a material with one of the older textures"""
    mat(name, color, tex=tex + ".jpg", normal=tex + "_n.jpg", tile=tile, **k)


def P(name, color, **k):
    mat(name, color, spec=k.pop("spec", .06), **k)


M("asphalt", "#FFFFFF", "asphalt", 12, bump=.7)
M("paving", "#FFFFFF", "paving", 10, bump=.8)
M("brick_red", "#FFFFFF", "brick_red", 4.2, bump=.9)
M("brick_cream", "#FFFFFF", "brick_cream", 4.2, bump=.9)
for n, c in {"cream": "#F4E6C6", "blue": "#9CC3DC", "pink": "#EFB3B0", "mint": "#A9D3B6", "yellow": "#F2CE78", "white": "#F4F1EA", "grey": "#AEB2B8", "teal": "#4F9A96", "terracotta": "#D98259", "lilac": "#BFB0DE"}.items():
    M("stucco_" + n, c, "stucco", 7, bump=.5)
M("checker", "#FFFFFF", "checker", 8, n=False, spec=.25, power=60)
M("roofing", "#8B8F95", "stucco", 5, bump=.8)
M("curb", "#D9D5CC", "stucco", 6, bump=.4)
O("oak", "#FFFFFF", "oak", 3.2, bump=.6)
O("planks", "#FFFFFF", "planks", 3.2, bump=.8)
O("darkwood", "#FFFFFF", "darkwood", 3.2, bump=.6)
O("steel", "#C3CBD6", "metal", 2, bump=.4, spec=.6, power=42, flat=.12)
O("steel_dark", "#6C7480", "metal", 2, bump=.4, spec=.45, power=36, flat=.08)
O("iron", "#3B3F46", "metal", 2, bump=.5, spec=.3, power=26)
O("gold", "#F2BC4A", "metal", 2.5, bump=.3, spec=.7, power=36, flat=.25)
O("bark", "#C7B39C", "bark", 3, bump=1)
O("grass", "#CFE8B0", "grass", 9, bump=.4)
for n, c in {"red": "#D0302C", "white": "#FBF6EA", "green": "#3E8F5B", "blue": "#3C6FB5", "yellow": "#F4BC3C", "teal": "#2F8C88"}.items():
    O("cloth_" + n, c, "fabric", 2.2, bump=.4, spec=.02, flat=.12)
O("cape_red", "#D81E26", "fabric", 1.5, bump=.5, spec=.08, power=18, flat=.22)
O("cape_in", "#A5141C", "fabric", 1.5, bump=.5, spec=.05, flat=.18)
O("cape_blue", "#1F5FE0", "fabric", 1.5, bump=.5, spec=.08, power=18, flat=.22)
# plain paints
for n, c in {"white": "#F7F4EC", "black": "#1E1E22", "dark": "#33363D", "green": "#2F5F4B", "red": "#CF3A32", "yellow": "#F5BE3A", "blue": "#3D74B8", "cream": "#F3E3BF", "grey": "#9EA3A9", "brown": "#7B5235", "orange": "#EE8A32", "teal": "#2E8480", "pink": "#F09AA8"}.items():
    P("p_" + n, c, spec=.12, power=30)
P("line", "#F0EDE2", spec=.02)
P("line_y", "#F0BE3C", spec=.02)
P("rubber", "#24252A", spec=.08)
P("chrome", "#D7DCE2", spec=.9, power=60, flat=.18)
# the lorry
P("truck_blue", "#2F6FC4", spec=.45, power=48, flat=.10)
P("truck_blue_dark", "#1E4C8E", spec=.35, power=40)
M("box_white", "#F4F4F0", "corrugated", 5, bump=.5, spec=.2, flat=.08)
M("truck_side", "#FFFFFF", "truck_side", 1, n=False, flat=.12)
M("plate", "#FFFFFF", "plate", 1, n=False, flat=.2)
P("engine", "#4A4D53", spec=.35)
mat("lamp_on", "#FFF6D6", unlit=True, glow=True, noShadow=True)
mat("lamp_amber", "#FFB13B", unlit=True, glow=.5, noShadow=True)
mat("lamp_red", "#D92B2B", spec=.5, flat=.45)
mat("bulb", "#FFE2A0", unlit=True, glow=.7, noShadow=True)
mat("win_sky", "#6F9CC4", spec=.9, power=90, flat=.35)       # glass of closed buildings: painted sky
mat("win_sky2", "#8FB9DA", spec=.9, power=90, flat=.4)
mat("win_dark", "#31455C", spec=.9, power=90, flat=.15)
mat("win_warm", "#FFD58A", spec=.6, power=60, flat=.55)
mat("glass", "#CBE6F0", blend=True, alpha=.28, spec=1.0, power=90, noShadow=True, double=True)
mat("screen", "#1C2A38", spec=.95, power=100, flat=.06)
for g in ("menu", "aboard", "closed", "price", "mabel", "paperfox", "pete", "suds", "hank", "daisy", "pixelpit", "crumb", "happyfeet", "groove", "rosie", "bubble", "token", "toy", "bigbun", "sharp", "paws", "fone", "leafcup", "wheels"):
    M("s_" + g, "#FFFFFF", g, 1, n=False, flat=.22, spec=.02)
for g in ("poster1", "poster2", "poster3", "billboard", "cereal_front", "cereal_back"):
    M("s_" + g, "#FFFFFF", g, 1, n=False, flat=.25, spec=.02)
mat("blox_in", "#2C97FF", unlit=True, glow=True); mat("blox_offi", "#24405E"); mat("blox_offe", "#6E8496"); mat("blox_edge", "#D6F4FF", unlit=True, glow=True)
mat("beam_core", "#FFFFFF", unlit=True, glow=True, noShadow=True)
mat("beam_out", "#0038FF", unlit=True, glow=True, blend=True, alpha=.74, noShadow=True)
mat("water", "#7CC6E8", blend=True, alpha=.72, spec=1.0, power=90, noShadow=True)
mat("lava", "#FF8A2B", unlit=True, glow=True, noShadow=True)
mat("win_hole", "#141A22", spec=.1)
P("cat", "#E8943A"); P("cat2", "#8B8F96"); P("hoodie", "#2B2634", spec=.02); P("hood_in", "#08080A", spec=0); P("tin", "#D8DDE3", spec=.9, power=60, flat=.1)
for n, c in {"A": "#63A541", "B": "#82BF50", "C": "#4B8A3B"}.items():
    mat("leaf" + n, c, spec=.02, flat=.2)
for n, c in {"apple": "#D8342E", "orange": "#F28C28", "lemon": "#F7D23E", "green": "#7DB93C", "melon": "#3E8C43", "plum": "#6A3D8A", "tomato": "#E2472F", "banana": "#F8DA55", "flower": "#F27FA4"}.items():
    mat("f_" + n, c, spec=.25, power=30, flat=.18)
P("plasterboard", "#EADFCB", spec=.02)
P("rubble", "#B9AFA0", spec=.02)
P("coffee", "#5B3622", spec=.4, power=50)
P("china", "#FBF8F0", spec=.5, power=60, flat=.15)


def img(w, h, m, d=.02):
    """a flat picture w x h facing +z with its whole image on it (material with tile 1)"""
    q = Mesh([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [(0, 1, 2), (0, 2, 3)])
    q.uv = np.array([[(0, 0), (1, 0), (1, 1)], [(0, 0), (1, 1), (0, 1)]], float)
    return q


def fine(m, L):
    """cut every edge longer than L in halves (edge by edge, so neighbours stay joined) until none is left: metal that can be dented"""
    for _ in range(9):
        V, F = m.V, m.F
        # weld by position so neighbouring faces agree
        E = np.stack([F, np.roll(F, -1, 1)], -1)                                  # (n, 3, 2): edge k runs from corner k to k + 1
        ln = np.linalg.norm(V[E[..., 0]] - V[E[..., 1]], axis=-1)
        cut = ln > L
        if not cut.any():
            break
        mid, out, uv, col = {}, [], [], []
        V = list(V)
        def mp(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid:
                mid[k] = len(V); V.append((V[a] + V[b]) / 2)
            return mid[k]
        for i, f in enumerate(F):
            c = cut[i]
            U = m.uv[i] if m.uv is not None else None
            K = m.col[i] if m.col is not None else None
            pts = [(f[0], 0), (f[1], 1), (f[2], 2)]
            p = [(mp(f[k], f[(k + 1) % 3]), k) if c[k] else None for k in range(3)]
            at = lambda A, q, m_: None if A is None else ((A[q[1]] + A[(q[1] + 1) % 3]) / 2 if m_ else A[q[1]])
            n = int(c.sum())
            a = [(pts[k][0], at(U, pts[k], 0), at(K, pts[k], 0)) for k in range(3)]
            b = [(p[k][0], at(U, p[k], 1), at(K, p[k], 1)) if p[k] else None for k in range(3)]
            if n == 0:
                T = [(a[0], a[1], a[2])]
            elif n == 3:
                T = [(a[0], b[0], b[2]), (b[0], a[1], b[1]), (b[2], b[1], a[2]), (b[0], b[1], b[2])]
            elif n == 1:
                k = int(np.argmax(c)); T = [(a[k], b[k], a[(k + 2) % 3]), (b[k], a[(k + 1) % 3], a[(k + 2) % 3])]
            else:
                k = int(np.argmin(c)); q1, q2 = (k + 1) % 3, (k + 2) % 3            # edge k is whole; q1, q2 are cut
                T = [(a[q2], b[q2], b[q1]), (a[k], a[q1], b[q1]), (a[k], b[q1], b[q2])]
            for t in T:
                out.append([v[0] for v in t])
                if U is not None: uv.append([v[1] for v in t])
                if K is not None: col.append([v[2] for v in t])
        m = Mesh(np.array(V), out, np.array(uv) if uv else None, m.crease, np.array(col) if col else None)
    return m


def jmesh(name):
    return f"/assets/city/{name}.glb"
