"""Super noob's red cape: assets/city/cape.glb (the cloth, moved by the engine's wind "cape") and cape_clasp.glb (two gold clasps and the shoulder straps).
Joint-local to "root" (pivot y 3, torso from y -1 to 1, back face z -.5)."""
from sets.city.mats import *
from tools.clothkit import cape

TOP, LEN, BACK = .93, 3.75, -.60


def build(red="cape_red", gem="p_red", name="cape"):
    m = Model()
    q = cape(y_top=TOP, y_bot=TOP - LEN, w0=1.95, w1=3.1, z0=BACK, z1=BACK, folds=7, depth=.11, t=.05, nu=34, nv=26)
    m.add(q, red); m.save(f"assets/city/{name}.glb")
    c = Model()
    for s in (-1, 1):
        c.add(box([.34, .07, 1.02], .025).move(s * .74, 1.03, -.06), red)
        c.add(box([.34, .30, .07], .025).move(s * .74, .93, .52), red); c.add(box([.34, .22, .09], .025).move(s * .74, .95, -.57), red)
        c.add(cyl(.21, h=.1, seg=22, bevel=.03).rot(90, 0, 0).move(s * .74, .80, .53), "gold"); c.add(sphere(.1, .1, .06, 12, 8).move(s * .74, .80, .65), gem)
    c.save(f"assets/city/{name}_clasp.glb"); print("cape", m.tris(), c.tris(), m.bounds())
    zfight(c, name="clasp", limit=5)


if __name__ == "__main__":
    build(); build("cape_blue", "p_blue", "cape_blue")   # the super guest's
