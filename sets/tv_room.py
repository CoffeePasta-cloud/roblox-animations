"""TV room (living room with a big TV): sofa facing the TV, armchair, coffee table, Christmas tree, floor lamp, window (the family-sneeze set, as a function).

    from sets.tv_room import tv_room
    PROPS += tv_room(ox=0.0)

Room x -14..14, z -11 (TV wall) .. 11, ceiling 12. The sofa seat top is y 2.0 at z 4.8 (faces -z); the armchair (x -8.4, z 4) seat top is
y 2.1 (faces +x). "lamp": the floor lamp's (x, z). "tv": a PNG url drawn on the TV screen (7.5 x 3.95) in place of the blue glow.
"""
import math

PI = math.pi


def tv_room(ox=0.0, oz=0.0, lamp=(6.6, 7.6), tv=None):
    props = []

    def L(size, pos, color=None, **kw):
        p = {"size": [round(v, 4) for v in size], "pos": [round(pos[0] + ox, 4), round(pos[1], 4), round(pos[2] + oz, 4)]}
        if color:
            p["color"] = color
        p.update(kw)
        props.append(p)

    X0, X1, Z0, Z1, H, T = -14.0, 14.0, -11.0, 11.0, 12.0, 0.6
    WALL, WALL2, CEIL = "#DCE6EE", "#CFDCE6", "#F4F1EA"
    PLANK = ["#A9764A", "#9F6E43", "#A57249"]


    pw = 1.6
    for i in range(int(round((Z1 - Z0) / pw)) + 1):
        z0 = Z0 + pw * i
        if z0 >= Z1:
            break
        w = min(pw, Z1 - z0)
        L([X1 - X0, 0.4, w - 0.05], [0, -0.2, z0 + w / 2], PLANK[i % 3], floor=True, noShadow=True)
    L([X1 - X0, 0.3, Z1 - Z0], [0, -0.55, 0], "#5A3E28", floor=True, noShadow=True)
    L([X1 - X0 + 2 * T, 0.5, Z1 - Z0 + 2 * T], [0, H + 0.25, 0], CEIL, flat=True, noShadow=True)
    L([3.0, 0.2, 3.0], [0, H - 0.1, 0], None, shape="cylinder", glow="#FFF4DE")          # ceiling light
    L([T, H, Z1 - Z0 + 2 * T], [X1 + T / 2, H / 2, 0], WALL)                              # right
    L([X1 - X0, H, T], [0, H / 2, Z0 - T / 2], WALL2)                                     # back (TV wall)
    L([X1 - X0, H, T], [0, H / 2, Z1 + T / 2], WALL2)                                     # front (behind the sofa)
    # left wall with a window z -5..1, y 3.5..9
    WZ0, WZ1, WY0, WY1 = -5.0, 1.0, 3.5, 9.0
    L([T, H, WZ0 - Z0 + T], [X0 - T / 2, H / 2, (Z0 - T + WZ0) / 2], WALL)
    L([T, H, Z1 + T - WZ1], [X0 - T / 2, H / 2, (WZ1 + Z1 + T) / 2], WALL)
    L([T, WY0, WZ1 - WZ0], [X0 - T / 2, WY0 / 2, (WZ0 + WZ1) / 2], WALL)
    L([T, H - WY1, WZ1 - WZ0], [X0 - T / 2, (H + WY1) / 2, (WZ0 + WZ1) / 2], WALL)
    WCZ, WCY = (WZ0 + WZ1) / 2, (WY0 + WY1) / 2
    L([0.8, 0.36, WZ1 - WZ0 + 0.5], [X0 + 0.1, WY0 - 0.1, WCZ], "#F6F5F0")               # sill
    L([0.16, 0.18, WZ1 - WZ0 - 0.4], [X0 - 0.27, WCY, WCZ], "#F6F5F0")                    # cross bar
    L([0.28, WY1 - WY0 - 0.2, 0.18], [X0 - 0.27, WCY, WCZ], "#F6F5F0")
    L([0.06, WY1 - WY0 - 0.3, WZ1 - WZ0 - 0.3], [X0 - 0.5, WCY, WCZ], "#DDEEF7", alpha=0.15)
    L([0.5, 20, 30], [X0 - 12, 6, WCZ], "#26345E", flat=True, noShadow=True)              # evening sky outside
    for k in range(4):                                                                     # curtains
        for side, z0 in ((-1, WZ0 - 1.4), (1, WZ1 + 0.1)):
            L([0.06, WY1 - WY0 + 3.0, 0.42], [X0 + (0.45 if k % 2 else 0.6), WCY - 0.5, z0 + 0.33 * k], "#8E2F3C", rotY=0.3 if k % 2 else -0.3)
    L([0.14, 0.14, WZ1 - WZ0 + 3.2], [X0 + 0.7, WY1 + 0.7, WCZ], "#6B4A33")
    SK = "#CDBFAA"
    L([X1 - X0 - 0.04, 0.5, 0.14], [0, 0.35, Z0 + 0.07], SK)
    L([0.14, 0.5, Z1 - Z0 - 0.3], [X1 - 0.07, 0.36, 0], SK)

    # TV wall: stand, TV, glowing screen, speakers, shelves
    L([9.0, 2.0, 2.2], [0, 1.0, Z0 + 1.1], "#3B3B40")
    for i in range(3):
        L([2.6, 1.4, 0.06], [-2.9 + 2.9 * i, 1.0, Z0 + 2.23], "#4A4A50")
    L([8.0, 4.4, 0.35], [0, 5.2, Z0 + 0.2], "#151517")                                   # TV frame
    L([7.5, 3.95, 0.06], [0, 5.2, Z0 + 0.41], "#101014" if tv else None, **({} if tv else {"glow": "#6FA8E8"}), id="tv")              # screen
    L([1.0, 2.4, 1.0], [-5.6, 3.2, Z0 + 1.1], "#222226")                                 # speakers
    L([1.0, 2.4, 1.0], [5.6, 3.2, Z0 + 1.1], "#222226")
    L([3.2, 0.16, 1.2], [-8.6, 7.2, Z0 + 0.6], "#7A5636")                                # wall shelf + books
    for i in range(6):
        L([0.3, 1.0 + 0.1 * (i % 3), 0.9], [-9.8 + 0.42 * i, 7.8 + 0.05 * (i % 3), Z0 + 0.6], ["#D9473B", "#3B7DD8", "#F2B93B", "#4CAF6A", "#8E5CC2", "#F08A3C"][i])
    L([2.6, 1.8, 0.12], [8.6, 7.5, Z0 + 0.06], "#F4EFE3")                                 # framed photo
    L([2.2, 1.4, 0.06], [8.6, 7.5, Z0 + 0.15], "#7FA7C9")

    # sofa (faces -z, toward the TV): seat top y 2.0
    SZ = 4.8
    L([9.0, 1.4, 3.2], [0, 0.7, SZ], "#55606E", noCollide=True)
    L([8.2, 0.6, 3.0], [0, 1.7, SZ - 0.05], "#66727F", noCollide=True)                    # seat cushions
    L([0.06, 0.5, 2.9], [0, 1.72, SZ - 0.05], "#55606E", noCollide=True)                  # cushion seam
    L([9.0, 4.2, 1.0], [0, 2.1, SZ + 2.1], "#55606E", noCollide=True)                    # back
    for sx in (-1, 1):
        L([0.9, 2.7, 3.7], [sx * 4.95, 1.35, SZ + 0.25], "#4C5662", noCollide=True)       # arms
        L([1.6, 1.5, 0.5], [sx * 3.2, 2.85, SZ + 1.35], "#E3B04B" if sx < 0 else "#C55A4A", rotX=-0.2, noCollide=True)   # throw pillows
    L([1.1, 0.1, 0.6], [2.4, 2.06, SZ - 0.3], "#1E1E22", noCollide=True)                   # TV remote on the cushion
    # coffee table, rug
    L([5.4, 0.3, 2.6], [0, 1.55, 0.3], "#7A5636")
    for sx in (-1, 1):
        for sz in (-1, 1):
            L([0.3, 1.4, 0.3], [sx * 2.4, 0.7, 0.3 + sz * 1.0], "#5E412A")
    L([1.0, 0.5, 1.0], [-1.2, 1.95, 0.4], "#F1F1EC", shape="cylinder")                    # mug
    L([1.6, 0.12, 1.1], [1.0, 1.76, 0.1], "#3B7DD8")                                       # magazine
    L([16, 0.06, 10], [0, 0.03, 1.5], "#B5473A", floor=True, noShadow=True)
    L([14, 0.06, 8], [0, 0.09, 1.5], "#D8B38A", floor=True, noShadow=True)
    # armchair for the kid (faces +x, toward dad): seat top y 2.3
    AX, AZ = -8.4, 4.0
    L([3.2, 1.6, 3.2], [AX, 0.8, AZ], "#7A8C5E", noCollide=True)
    L([2.6, 0.5, 2.6], [AX + 0.2, 1.85, AZ], "#8A9C6E", noCollide=True)
    L([0.9, 4.2, 3.2], [AX - 2.05, 2.1, AZ], "#7A8C5E", noCollide=True)
    for sz in (-1, 1):
        L([3.2, 2.6, 0.7], [AX, 1.3, AZ + sz * 1.95], "#6E8054", noCollide=True)
    # floor lamp beside the sofa, side table
    L([1.0, 0.12, 1.0], [lamp[0], 0.12, lamp[1]], "#2F2F33", shape="cylinder")
    L([0.16, 6.0, 0.16], [lamp[0], 3.1, lamp[1]], "#2F2F33", shape="cylinder")
    L([1.8, 1.4, 1.8], [lamp[0], 6.6, lamp[1]], "#F4EBDC", shape="cylinder")
    L([0.6, 0.5, 0.6], [lamp[0], 6.2, lamp[1]], None, shape="sphere", glow="#FFE6B0")
    L([1.8, 2.0, 1.8], [-6.2, 1.0, 7.8], "#7A5636")
    L([0.6, 0.9, 0.6], [-6.2, 2.45, 7.8], "#2F6FB3", shape="cylinder")
    # Christmas tree in the back-left corner with glowing baubles and a star
    TX_, TZ_ = -11.0, -8.0
    L([0.6, 1.2, 0.6], [TX_, 0.6, TZ_], "#6B4A33", shape="cylinder")
    for i, (d, h) in enumerate(((4.4, 2.6), (3.6, 2.4), (2.7, 2.2), (1.7, 1.9))):
        L([d, h, d], [TX_, 1.9 + i * 1.6, TZ_], "#2E6B3A" if i % 2 else "#357A42", shape="cylinder")
    for i in range(12):
        a = i * 2.4
        r = 2.1 - 0.15 * (i % 4) * 3 / 3 - 0.35 * (i // 4)
        L([0.36, 0.36, 0.36], [TX_ + r * math.cos(a), 2.2 + 1.3 * (i // 4) + 0.3 * (i % 2), TZ_ + r * math.sin(a)], None,
          shape="sphere", glow=["#FF4D4D", "#FFD447", "#4DA6FF", "#FF7AE0"][i % 4])
    L([0.7, 0.7, 0.7], [TX_, 8.6, TZ_], None, shape="sphere", glow="#FFE680")
    L([1.6, 1.0, 1.2], [TX_ + 1.6, 0.5, TZ_ + 1.8], "#D9473B")                            # gifts
    L([1.2, 0.8, 1.2], [TX_ + 2.6, 0.4, TZ_ + 0.4], "#3B7DD8")
    # door on the right wall
    L([0.5, 7.8, 4.6], [X1 - 0.25, 3.9, 5.5], "#F6F5F0")
    L([0.56, 7.4, 4.0], [X1 - 0.3, 3.7, 5.5], "#B98E5C")
    if tv:
        L([7.5, 3.95], [0, 5.2, Z0 + 0.46], decal=tv, rotY=PI, unlit=True)
    return props
