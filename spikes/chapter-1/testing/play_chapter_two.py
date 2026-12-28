# Rough tool for balance runs. An ERR line that ends at (4, 0, 0) is a loss: the game started over.
# play chapter 2 with a simple player, for several evenings:  s2.py ROM plans policies seeds [v]
import sys
import heapq
import struct
import tempfile
from concurrent.futures import ProcessPoolExecutor

import test_chapter as t

ROM = sys.argv[1]
sy = {
    s.split()[0]: int(s.split()[1], 16) - 0x8000000 for s in open(t.HERE / "symbols.txt") if s.strip() and s[0] != "#"
}
data = open(ROM, "rb").read()
FOOT = data[sy["TerrainTable_MovCost_CommonT1Normal"] :][:65]
HORSE = data[sy["TerrainTable_MovCost_HorseT1Normal"] :][:65]
ARM = data[sy["TerrainTable_MovCost_ArmorNormal"] :][:65]
MOVE = {0x11: (7, HORSE), 3: (4, ARM)}
TR = dict(harrod="lance", odo="axe", bram="axe")
PLANS = {
    "Swalls": dict(fenn=["rubble", "medicine"], gunda=["gate", "wall"], tutor="harrod", train=TR),
    "Sblock": dict(
        fenn=["medicine", ("battlefield", "lance", "harrod")],
        gunda=["wall", "barricade stairs"],
        tutor="harrod",
        train=TR,
    ),
    "none": {},
    "heal": dict(mirel=["heal"]),
    "wake": dict(mirel=["kesh", "bram", "heal"], tutor="kesh", train=TR),
    "wake4": dict(
        mirel=["wren", "bram", "kesh"],
        fenn=["rubble", ("battlefield", "axe", "odo")],
        gunda=["barricade stairs", ("mend", "odo")],
        tutor="tamsin",
        train=TR,
    ),
    "walls": dict(
        mirel=["bram", "kesh", "heal"], fenn=["rubble", "medicine"], gunda=["gate", "wall"], tutor="harrod", train=TR
    ),
    "arms": dict(
        mirel=["bram", "kesh", "heal"],
        fenn=[("battlefield", "lance", "harrod"), "rubble"],
        gunda=[("mend", "harrod"), ("forge", "sword", "joss")],
        tutor="harrod",
        train=TR,
    ),
    "block": dict(
        mirel=["bram", "pell", "heal"],
        fenn=["medicine"],
        gunda=["barricade west", "barricade stairs"],
        tutor="harrod",
        train=TR,
    ),
    "edge": dict(
        mirel=["bram", "kesh", "heal"],
        fenn=[("camp", "kesh")],
        gunda=[("mend", "kesh"), "gate"],
        tutor="tamsin",
        train=TR,
    ),
}


def bfs(g, terr, start, mv, cost, foes):
    d = {start: 0}
    h = [(0, start)]
    while h:
        c, (x, y) = heapq.heappop(h)
        if c > d[(x, y)]:
            continue
        for a in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if not (0 <= a[0] < 32 and 0 <= a[1] < 30) or a in foes:
                continue
            k = cost[terr[a[1]][a[0]]]
            if k > 127:
                continue
            n = c + k
            if n <= mv and n < d.get(a, 99):
                d[a] = n
                heapq.heappush(h, (n, a))
    return d


def terrain(g):
    rows = struct.unpack("<I", g.read(t.TERRAIN_MAP, 4))[0]
    ptr = struct.unpack("<30I", g.read(rows, 120))
    return [g.read(p, 32) for p in ptr]


STAIRS = [(15, 8), (16, 8), (17, 8), (16, 7), (15, 7), (17, 7), (16, 6), (15, 6)]
SPLIT = {
    1: (11, 11),
    0x11: (10, 8),
    3: (15, 16),
    0xA: (16, 16),
    0x1A: (20, 15),
    0x20: (20, 14),
    8: (19, 13),
    5: (18, 11),
}
BACK = {1: (16, 8), 0x11: (15, 8), 3: (16, 9), 0xA: (17, 8), 0x1A: (15, 9), 0x20: (17, 9), 8: (16, 7), 5: (16, 6)}


def act(g, policy):
    terr = terrain(g)
    order = [u for u in g.units("blue") if not u["state"] & (t.DEAD | t.ACTED)]
    if policy == "stairs":
        order.sort(key=lambda u: -u["health"])
    for idx, u0 in enumerate(order):
        T = g.turn
        u = g.unit(u0["id"])
        if u["state"] & (t.DEAD | t.ACTED):
            continue
        foes = {f["at"]: f for f in g.units("red") if not f["state"] & t.DEAD and f["at"][0] < 40}
        friends = {
            f["at"] for a in ("blue", "green") for f in g.units(a) if not f["state"] & t.DEAD and f["id"] != u["id"]
        }
        mv, cost = MOVE.get(u["id"], (5, FOOT))
        d = bfs(g, terr, u["at"], mv, cost, foes)
        free = [p for p in d if p not in friends]
        rng = (2,) if u["id"] == 8 else (1,)
        if u["id"] == 5:
            rng = ()
        post = (
            STAIRS[min(idx, 7)]
            if policy == "stairs"
            else (SPLIT if policy == "split" and g.turn < 5 else BACK)[u["id"]]
        )
        allowed = free if policy != "stairs" else [p for p in free if p in STAIRS]
        opts = []
        weak = u["health"] < 8 and policy != "stairs"
        for p in allowed:
            n = [f for f in foes if abs(f[0] - p[0]) + abs(f[1] - p[1]) in rng]
            if n and not weak:
                tgt = min(foes[f]["health"] for f in n)
                near = sum(abs(f[0] - p[0]) + abs(f[1] - p[1]) <= 6 for f in foes)
                if policy != "stairs" and abs(p[0] - post[0]) + abs(p[1] - post[1]) > 6:
                    continue
                opts.append((tgt + 2 * len(n) + near - 3 * (terr[p[1]][p[0]] == 0x1C), p, len(n)))
        if opts:
            _, p, _ = min(opts)
            g.command(u["id"], *p, 0)
            for _ in range(3):
                g.press("A", 40)
            g.wait(200)
            alive = g.take_control()
            if not alive:
                return False
            if g.turn != T:
                return True
            continue
        if weak and t.VULNERARY in u["items"]:
            pass
        if post in d and post not in friends:
            best = post
        else:
            full = bfs(g, terr, post, 99, cost, ())
            c = [(full.get(p, 99), p) for p in free]
            if not c:
                continue
            best = min(c)[1]
        if u["id"] == 5:
            hurt = [f for f in g.units("blue") if not f["state"] & t.DEAD and f["id"] != 5 and f["health"] < 14]
            spots = [
                (f["health"], p) for f in hurt for p in free if abs(f["at"][0] - p[0]) + abs(f["at"][1] - p[1]) == 1
            ]
            if spots:
                g.command(5, *min(spots)[1], 0)
                for _ in range(3):
                    g.press("A", 40)
                g.wait(300)
                g.take_control()
                continue
        g.command(u["id"], *best, -1)
        for _ in range(2):
            g.press("B", 10)
        if g.turn != T or g.read(t.PLAY_STATE + 0xF, 1)[0]:
            return True
    return True


class G(t.Game):
    def take_control(s, tries=60):
        for _ in range(3):
            try:
                return super().take_control(tries)
            except AssertionError:
                for _ in range(8):
                    s.press("B", 20)
        raise AssertionError("stuck")

    def command(s, *a):
        s.cmds.append(a)
        s.cmds = s.cmds[-4:]
        super().command(*a)


def run(a):
    plan, policy, seed = a
    g = G(ROM, PLANS[plan])
    g.cmds = []
    g.wait(seed * 7)
    for i in range(3):
        g.send(f"p {0x3000000 + 2 * i:x} {(seed * 37 + i * 11) & 255:x}")
    alive = True
    out = []
    try:
        while alive and g.turn < 9 and "LADDERS_WON" not in g.seen:
            T0 = g.turn
            alive = act(g, policy)
            if alive and g.turn == T0:
                g.wait(20)
                if g.read(t.PLAY_STATE + 0xF, 1)[0] != 0 or all(
                    u["state"] & (t.ACTED | t.DEAD) for u in g.units("blue")
                ):
                    alive = g.take_control()
                else:
                    alive = g.end_turn()
            out.append(
                (
                    T0,
                    g.gate(),
                    [
                        (hex(u["id"])[2:], u["at"], u["health"])
                        for a in ("blue", "red")
                        for u in g.units(a)
                        if not u["state"] & t.DEAD
                    ],
                )
            )
    except AssertionError as e:
        out.append(("ERR", str(e), g.cmds))
        g.send(f"s {tempfile.gettempdir()}/err{plan}.ppm")
    w = "WON" if "LADDERS_WON" in g.seen else "lost" if not alive else "ERR"
    try:
        s = (
            sum(not u["state"] & t.DEAD for u in g.units("blue")),
            sum(not u["state"] & t.DEAD for u in g.units("red")),
            g.turn,
        )
    except Exception:
        s = 0
    if w != "ERR" and len(out) > 1:
        last = out[-2]
        s = (sum(int(x[0], 16) < 0x40 for x in last[2]), sum(int(x[0], 16) >= 0x80 for x in last[2]), out[-1][0])
    r = [x for x in g.seen if x == "THRONE_LOST"]
    g.close()
    return plan, policy, seed, w, s, r, out


if __name__ == "__main__":
    jobs = [(p, q, s) for p in sys.argv[2].split(",") for q in sys.argv[3].split(",") for s in range(int(sys.argv[4]))]
    res = {}
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(run, jobs):
            res.setdefault(r[:2], []).append((r[3],) + tuple(r[4] or ()))
            if len(sys.argv) > 5:
                print(*r[:6])
                [print("   ", line) for line in r[6]]
    for k, v in res.items():
        print(
            "%-9s%-7s" % k,
            "won %d of %d" % (sum(x[0] == "WON" for x in v), len(v)),
            " [survivors, enemies left, turn]",
            [x[1:] if x[0] != "ERR" else x for x in v],
        )
