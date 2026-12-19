# Generates story.json for "In dieser Stadt ist jeder Kurde".
#   python projects/kurden/make_story.py
# Word indices refer to projects/kurden/words.json (script.txt counted from 0).
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- output format: TikTok 9:16, 1080 x 1920, 30 fps
OUT_W, OUT_H = 1080, 1920
def fit_fov(fov):
    """shots are composed for a 3:4 frame; keep the same horizontal view in the taller 9:16 frame"""
    return round(math.degrees(2 * math.atan(math.tan(math.radians(fov) / 2) * (3 / 4) / (OUT_W / OUT_H))), 2)
WORDS = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]

# ---------------------------------------------------------------- places
STREET = "kurdTown"
TEA = {"teahouse": {"side": "left", "tables": 2}}          # tables at x -12.6, z 16.5 and 9.5 (under the ÇAYXANE sign)
WED = {"wedding": {"z0": -6, "z1": -60}}                    # dance floor about z -14 .. -52
NIGHT_TOWN = {"lights": {"hemi": {"sky": "#6a7aa8", "ground": "#2a2a3a", "intensity": 1.1}, "key": {"color": "#ffd8a8", "intensity": 1.6, "from": [0.5, 0.7, 0.7], "shadow": True}},
              "sky": {"top": "#10183a", "horizon": "#3a3a6a", "gradientHeight": 0.5, "haze": "#3a3a6a", "hazeHeight": 0.03, "cloudLight": "#3a4070", "cloudDark": "#1a2040", "cloudCover": 0.2, "cloudScale": 1, "cloudSeed": 3},
              "fog": {"color": "#2a2c4a", "density": 0.006}}
KITCHEN_DAY = {"lights": {"hemi": {"sky": "#f2ebe2", "ground": "#8a7a6a", "intensity": 2.0}, "key": {"color": "#fff4e2", "intensity": 1.9, "from": [0.5, 0.8, 0.7], "shadow": True}}}
KITCHEN_NOON = {"lights": {"hemi": {"sky": "#fff6e8", "ground": "#9a8a7a", "intensity": 2.2}, "key": {"color": "#ffffff", "intensity": 2.2, "from": [0.3, 0.9, 0.6], "shadow": True}}}
KITCHEN_EVE = {"lights": {"hemi": {"sky": "#d8a888", "ground": "#5a3a3a", "intensity": 1.6}, "key": {"color": "#ffb878", "intensity": 2.0, "from": [0.6, 0.4, 0.7], "shadow": True}}}
KITCHEN_NIGHT_MIRROR = {"lights": {"hemi": {"sky": "#8a96c8", "ground": "#4a4050", "intensity": 1.5}, "key": {"color": "#ffd6a0", "intensity": 2.2, "from": [0.35, 0.6, -0.8], "shadow": True}}}
KITCHEN_NIGHT = {"lights": {"hemi": {"sky": "#7a86b8", "ground": "#3a3040", "intensity": 1.2}, "key": {"color": "#ffd6a0", "intensity": 1.8, "from": [0.4, 0.8, 0.8], "shadow": True}}}
KIT = {"chairs": [], "table": None}
KIT_TABLE = {"chairs": [], "table": {"x": -6.3, "z": -3.0, "yaw": 0, "length": 12, "width": 2.6, "height": 2.9}}  # x -12.3..-0.3, top surface y 3.04

def dish(x, z, appear=None, big=1.0):
    """a plate of goşt û birinc on a table top at y 3.0: rice mound with pieces of meat"""
    a = {} if appear is None else {"appear": appear}
    return [
        dict(shape="cyl", pos=[x, 3.07, z], size=[0.95 * big, 0.12, 0.85 * big], color="#f6f4ee", rough=0.4, **a),
        dict(shape="dome", pos=[x, 3.12, z], size=[0.72 * big, 0.55 * big], color="#f4ead0", **a),
        dict(shape="box", pos=[x + 0.25 * big, 3.55 * (1 if big <= 1 else 1.03) + 0.1 * (big - 1), z + 0.12], size=[0.32 * big, 0.2 * big, 0.26 * big], color="#7a3e22", rotY=20, **a),
        dict(shape="box", pos=[x - 0.22 * big, 3.5 + 0.1 * (big - 1), z - 0.1], size=[0.3 * big, 0.2 * big, 0.24 * big], color="#8a4a28", rotY=-15, **a),
        dict(shape="box", pos=[x + 0.02, 3.68 + 0.18 * (big - 1), z - 0.05], size=[0.28 * big, 0.18 * big, 0.24 * big], color="#6a3418", rotY=40, **a),
    ]

MIRROR = [  # a tall mirror on the back wall of the room (z = -11)
    dict(shape="box", pos=[-4, 5.2, -10.7], size=[4.6, 7.2, 0.3], color="#b8904a", rough=0.5),
    dict(shape="box", pos=[-4, 5.2, -10.5], size=[4.0, 6.6, 0.1], color="#b8d0e0", rough=0.05, metal=0.6),
    dict(shape="box", pos=[-6.5, 6.5, -10.45], size=[0.25, 2.0, 0.05], color="#ffffff", rough=0.1, rotZ=-30, glow=0.3),
]
DESK_LAMP = [dict(shape="box", pos=[3.5, 3.0, -8.5], size=[3.0, 3.0, 2.0], color="#8a5a34"),
             dict(shape="cyl", pos=[3.5, 5.0, -8.5], size=[0.5, 1.2, 0.8], color="#fff2c8", glow=0.9)]

# ---------------------------------------------------------------- helpers
def F(w):  # frame of a word, absolute
    return round(WORDS[w]["t"] * 30)

def lerp(a, b, u): return [a[i] + (b[i] - a[i]) * u for i in range(len(a))]

def push(pos, target, amount=0.18, fov=47, ease="linear", drift=None):
    end = lerp(pos, target, amount)
    if drift: end = [end[0] + drift[0], end[1] + drift[1], end[2] + drift[2]]
    return {"fov": fov, "keys": [{"u": 0, "pos": pos, "target": target}, {"u": 1, "pos": [round(v, 3) for v in end], "target": target, "ease": ease}]}

def whip(pos, target, side=8, amount=0.12, fov=47):
    off = [target[0] + side, target[1], target[2]]
    end = lerp(pos, target, amount)
    return {"fov": fov, "keys": [{"f": -1, "pos": pos, "target": off}, {"f": 4, "pos": pos, "target": target, "ease": "easeOutCubic"},
                                 {"u": 1, "pos": [round(v, 3) for v in end], "target": target, "ease": "linear"}]}

def close(x, z, yaw, s=1.0, dist=7.8, side=1.2, fov=40, amount=0.07, y=None):
    """close-up of a standing actor at (x, z) facing yaw degrees; head height scales with the actor"""
    hy = (4.7 if y is None else y) * s if y is None else y
    a = math.radians(yaw)
    fx, fz = math.sin(a), math.cos(a)          # where the actor faces
    rx, rz = fz, -fx                           # actor's left (from camera: right)
    # aim below the head so the face sits in the upper 30-45 % of the frame, clear of the captions
    cam = [x + fx * dist * s + rx * side, hy + 0.2 * s, z + fz * dist * s + rz * side]
    return push([round(v, 3) for v in cam], [x, hy - 1.15 * s, z], amount, fov)

def actor(ch, pos, yaw=0, faces=((0, "neutralTalk"),), talk=None, clips=(), **kw):
    a = {"character": ch, "pos": pos, "yaw": yaw, "faces": [], "clips": []}
    for k, v in faces:   # k: int local frame, or "w123" for a word
        a["faces"].append({"word": int(k[1:]), "v": v} if isinstance(k, str) else {"f": k, "v": v})
    for c, k in clips:
        a["clips"].append({"clip": c, "word": int(k[1:])} if isinstance(k, str) else {"clip": c, "at": k})
    if not a["clips"]: del a["clips"]
    if talk: a["talk"] = talk
    a.update(kw)
    return a

def crowd(count, area, facing=0, seed=1, walk=0.0, mood="calm", beards=0.55, **kw):
    c = {"palette": "kurd", "count": count, "area": area, "facing": facing, "seed": seed, "beards": beards, "mood": mood}
    if walk: c.update(walk=walk, bothWays=True)
    c.update(kw)
    return c

def shot(id, cue, set=STREET, look="BRIGHT_TOWN", setParams=None, actors=(), crowds=(), camera=None, vfx=(), sfx=(), shadow=None, lookOverrides=None, **kw):
    s = {"id": id, "cue": cue, "set": set, "look": look, "actors": list(actors), "camera": camera}
    if setParams: s["setParams"] = setParams
    if crowds: s["crowds"] = list(crowds)
    if vfx: s["vfx"] = list(vfx)
    if sfx: s["sfx"] = list(sfx)
    s["shadow"] = shadow or {"focus": [0, 0, 0], "extent": 40}
    if lookOverrides: s["lookOverrides"] = lookOverrides
    s.update(kw)
    camera["fov"] = fit_fov(camera.get("fov", 47))
    # motion blur only where the camera whips (it multiplies render time by 8 without a GPU)
    if "motionBlur" not in s:
        s["motionBlur"] = [[0, 5]] if any(k.get("f") == -1 for k in camera["keys"]) else "off"
    return s

def snd(type, word=None, at=None, gain=None, lead=None):
    x = {"type": type}
    if word is not None: x["word"] = word
    if at is not None: x["at"] = at
    if gain is not None: x["gain"] = gain
    if lead is not None: x["lead"] = lead
    return x

# street crowd presets (kept out of the walking lanes near the camera)
def street_crowd(seed, z0=-90, z1=-14, walk=0.5, mood="calm", count=46):
    return [crowd(count // 2, [-16, z0, -9.5, z1], 90, seed, walk, mood, walkDir=0),
            crowd(count // 2, [9.5, z0, 16, z1], -90, seed + 1, walk, mood, walkDir=0)]

POPS = ["pop_soft_in", "pop_c", "pop_b", "pop_soft", "bell_pop"]
_pop = [0]
def pop(word, gain=-2):
    _pop[0] += 1
    return snd(POPS[_pop[0] % len(POPS)], word=word, gain=gain)

# ---------------------------------------------------------------- shots
S = []
# 1 — In dieser Stadt ist jeder Kurde.  High over the street, a busy crowd, descending.
S.append(shot("01_stadt", 0, setParams=TEA, actors=[],
    crowds=[crowd(90, [-15, -170, 15, -10], 0, 3, 0.6, beards=0.6), crowd(30, [-16, -10, -9.5, 30], 90, 4, 0.4)],
    camera={"fov": 50, "keys": [{"u": 0, "pos": [0, 46, 60], "target": [0, 0, -60]}, {"u": 1, "pos": [0, 30, 40], "target": [0, 2, -50], "ease": "easeOutQuad"}]},
    shadow={"focus": [0, 0, -50], "extent": 90}, sfx=[snd("transition", at=0, gain=-4)]))
# 2 — Nur ich nicht.  The narrator alone in the middle of the road, bearded men all round.
S.append(shot("02_nur_ich", 6,
    actors=[actor("erzaehler", [0, 0], 0, [(0, "blank"), ("w8", "nervous")], clips=[("shrugOut", "w8")]),
            actor("dunkel", [-4.5, -6], 30, [(0, "happyArcs"), (14, "neutralTalk")]),
            actor("gross", [5, -7], -25, [(0, "dotSmile"), (10, "happyArcs")], scale=1.3)],
    crowds=street_crowd(6, walk=0.5),
    camera=push([0, 5.2, 14], [0, 4.1, 0], 0.2), sfx=[pop(7)]))
# 3 — Und ich will unbedingt auch Kurde werden.
S.append(shot("03_will", 9,
    actors=[actor("erzaehler", [0, 0], 0, [(0, "neutralTalk"), ("w12", "angryTalk"), ("w14", "bigHappy")], talk=[9, 15], clips=[("handUpQuick", "w12")])],
    crowds=street_crowd(7, walk=0.5),
    camera=close(0, 0, 0, dist=8.2, side=0.8)))
# 4 — Also schaue ich mir genau an, wie die das machen.  Peeking round a tree at the tea house.
S.append(shot("04_schaue", 16, setParams=TEA,
    actors=[actor("erzaehler", [-7.6, 26], -150, [(0, "neutralTalk"), ("w20", "smug")], look=[0.04, 0]),
            actor("onkel", [-12.6, 19.1], 90, [(0, "happyArcs"), (20, "neutralTalk")], clips=[("sit", -60), ("sipTea", 18)], prop="teaGlass", scale=1.3),
            actor("opa", [-14.87, 15.23], 61, [(0, "neutralTalk"), (24, "laugh")], clips=[("sit", -60)], talk=[16, 25]),
            actor("gross", [-12.6, 12.1], 90, [(0, "dotSmile"), (30, "happyArcs")], clips=[("sit", -60)], prop="teaGlass")],
    camera=push([-3.2, 5.0, 31], [-11.5, 4.3, 16], 0.16), shadow={"focus": [-11, 0, 18], "extent": 26}, sfx=[snd("whoosh_quick", at=2, gain=-4)]))
# 5 — Erstens: Bärte.  A row of beards: a quick pan along bearded faces.
S.append(shot("05_baerte", 26,
    actors=[actor("dunkel", [-4.5, 0], 0, [(0, "smug"), ("w27", "happyArcs")], clips=[("strokeBeard", "w27")]),
            actor("tanzD", [0, -0.5], 0, [(0, "neutralTalk"), ("w27", "smug")]),
            actor("onkel", [4.6, 0], 0, [(0, "blank"), ("w27", "smug")], scale=1.15)],
    crowds=street_crowd(9, walk=0.3),
    camera={"fov": 42, "keys": [{"u": 0, "pos": [-5, 5.4, 11.5], "target": [-4.5, 4.6, 0]}, {"u": 1, "pos": [4, 5.6, 11.0], "target": [4.6, 4.9, 0], "ease": "easeInOutQuad"}]},
    sfx=[snd("whoosh_air", at=0, gain=-5), pop(27)]))
# 6 — Mein Nachbar ist dreizehn.  The 13-year-old with a full beard, small, a school bag.
S.append(shot("06_nachbar", 28,
    actors=[actor("nachbar", [0, 0], 0, [(0, "bigHappy"), ("w31", "smug")], clips=[("wave", "w29")], scale=0.85)],
    crowds=street_crowd(11, walk=0.4),
    vfx=[{"type": "props", "items": [dict(shape="box", pos=[0, 2.9, -0.75], size=[1.6, 1.8, 0.7], color="#3a6ab8")]}],
    camera=whip([0.8, 4.6, 8.2], [0, 4.0, 0], side=-8, amount=0.1, fov=42), sfx=[snd("whoosh_short", at=0), pop(31)]))
# 7 — Er hat mehr Bart als mein Opa.
S.append(shot("07_opa", 32,
    actors=[actor("nachbar", [-2.4, 0], 20, [(0, "smug"), ("w35", "happyArcs")], clips=[("strokeBeard", "w34")], scale=0.85),
            actor("opa", [2.4, 0.3], -30, [(0, "neutralTalk"), ("w36", "hollowShock")], look=[-0.04, 0.01])],
    crowds=street_crowd(12, walk=0.4),
    camera=push([0.4, 5.0, 11.5], [0, 4.1, 0], 0.18), sfx=[pop(38)]))
# 8 — Zweitens: Goşt û birinc.  The dish, close, on the neighbours' table.
S.append(shot("08_goscht", 39, set="kitchen", look="INTERIOR_NEUTRAL", setParams=KIT_TABLE, lookOverrides=KITCHEN_DAY,
    actors=[],
    vfx=[{"type": "props", "items": dish(-6.4, -3.0, appear=F(40) - F(39), big=1.4)}, {"type": "steam", "pos": [-6.4, 4.0, -3.0], "count": 20, "spread": 0.5, "rise": 0.03, "size": 0.4, "opacity": 0.35}],
    camera=push([-4.2, 6.2, 1.6], [-6.4, 3.4, -3.0], 0.2, fov=40), shadow={"focus": [-6, 2, -3], "extent": 12}, sfx=[snd("transition", at=0, gain=-4), snd("bell_pop", word=40, gain=-2)]))
# 9 — Zum Frühstück Goşt û birinc.  Morning: the neighbours eat standing round the table (front two-shot, table low).
S.append(shot("09_fruehstueck", 43, set="kitchen", look="INTERIOR_NEUTRAL", setParams=KIT_TABLE, lookOverrides=KITCHEN_DAY,
    actors=[actor("nachbar", [-8.5, -6.0], 0, [(0, "bigHappy"), ("w45", "happyArcs")], scale=0.85),
            actor("opa", [-4.2, -6.0], 0, [(0, "neutralTalk"), ("w46", "laugh")], talk=[43, 44])],
    vfx=[{"type": "props", "items": dish(-8.5, -3.0, appear=F(45) - F(43)) + dish(-4.2, -3.0, appear=F(45) - F(43) + 2)}],
    camera=push([-6.2, 6.0, 7.5], [-6.3, 4.0, -4.5], 0.15), shadow={"focus": [-6, 2, -4], "extent": 14}, sfx=[pop(45)]))
# 10 — Zum Mittag Goşt û birinc.  Noon: bigger plates, a third eater.
S.append(shot("10_mittag", 48, set="kitchen", look="INTERIOR_NEUTRAL", setParams=KIT_TABLE, lookOverrides=KITCHEN_NOON,
    actors=[actor("nachbar", [-10, -6.0], 10, [(0, "happyArcs"), ("w50", "bigHappy")], scale=0.85),
            actor("opa", [-6.3, -6.0], 0, [(0, "laugh"), ("w51", "neutralTalk")]),
            actor("gross", [-2.4, -6.0], -10, [(0, "dotSmile"), ("w50", "bigHappy")], scale=1.15)],
    vfx=[{"type": "props", "items": dish(-10, -3.0, big=1.2) + dish(-6.3, -3.0, appear=F(50) - F(48), big=1.3) + dish(-2.4, -3.0, big=1.2)}],
    camera=push([-6.2, 6.4, 9.0], [-6.3, 4.0, -4.5], 0.18, drift=[1.5, 0, 0]), shadow={"focus": [-6, 2, -4], "extent": 14}, sfx=[snd("clock_tick", at=0, gain=-8), pop(50)]))
# 11 — Zum Abendessen? ... The narrator at their table at dusk, hopeful.
S.append(shot("11_abend", 53, set="kitchen", look="INTERIOR_NEUTRAL", setParams=KIT_TABLE, lookOverrides=KITCHEN_EVE,
    actors=[actor("erzaehler", [-6.3, -6.0], 0, [(0, "dotSmile"), ("w54", "neutralTalk")], look=[0, 0.03])],
    camera=push([-5.4, 5.6, 5.0], [-6.3, 4.4, -5.0], 0.1, fov=42), shadow={"focus": [-6, 2, -4], "extent": 12}))
# 12 — ... Goşt û birinc.  A huge mound lands in front of him: deadpan.
S.append(shot("12_abend_teller", 55, set="kitchen", look="INTERIOR_NEUTRAL", setParams=KIT_TABLE, lookOverrides=KITCHEN_EVE,
    actors=[actor("erzaehler", [-6.3, -6.0], 0, [(0, "deadpan"), (16, "blank")])],
    vfx=[{"type": "props", "items": dish(-6.3, -3.0, appear=2, big=2.0)}],
    camera=push([-6.0, 5.2, 4.0], [-6.3, 4.2, -4.6], 0.06, fov=42), shadow={"focus": [-6, 2, -4], "extent": 12}, sfx=[snd("bell_pop", at=2)]))
# 13 — Drittens: Hochzeiten.  The wedding: govend line, lights, bunting.
GOV = ["tanzA", "tanzB", "tanzC", "tanzD", "blond"]
def govend_line(z, x0=-11.2, chars=GOV, travel=None, extra=None):
    out = []
    for i, c in enumerate(chars):
        a = actor(c, [x0 + i * 5.6, z], 0, [(0, "happyArcs"), (12 + i * 3, "bigHappy")], clips=[("govend", -i * 2)])
        if travel: a["to"] = [x0 + i * 5.6 + travel, z]
        out.append(a)
    return out + (extra or [])
S.append(shot("13_hochzeit", 58, setParams=WED,
    actors=govend_line(-22, travel=2.5),
    crowds=[crowd(50, [-15, -58, 15, -32], 0, 21, mood="cheer", cheer=0.5), crowd(16, [-16, -30, -11, -8], 90, 22, mood="cheer", cheer=0.4), crowd(16, [11, -30, 16, -8], -90, 23, mood="cheer", cheer=0.4)],
    camera=push([2, 8.5, 6], [0, 4.0, -22], 0.2), shadow={"focus": [0, 0, -26], "extent": 40},
    sfx=[snd("transition", at=0, gain=-4), snd("crowd_cheer", word=59, gain=-12)]))
# 14 — Jeden Tag eine.  The wedding again, from the side, a big wide.
S.append(shot("14_jeden_tag", 60, setParams=WED,
    actors=govend_line(-26, chars=["tanzB", "leyla", "tanzD", "tanzA", "gross"], travel=-3),
    crowds=[crowd(70, [-15, -60, 15, -34], 0, 24, mood="cheer", cheer=0.6)],
    camera=push([-6, 12, 4], [0, 3.5, -28], 0.12, drift=[4, 0, 0]), shadow={"focus": [0, 0, -30], "extent": 45}, sfx=[pop(61)]))
# 15 — Und jedes Mal heiratet „ein Cousin".  Bride and groom, the narrator puzzled among the guests.
S.append(shot("15_cousin", 63, setParams=WED,
    actors=[actor("braeutigam", [-1.6, -24], 10, [(0, "bigHappy"), ("w66", "happyArcs")]),
            actor("braut", [1.6, -24], -10, [(0, "happyArcs"), ("w67", "bigHappy")]),
            actor("erzaehler", [6.5, -17], -40, [(0, "neutralTalk"), ("w67", "worried")], look=[-0.04, 0]),
            actor("dunkel", [-6.5, -18], 30, [(0, "bigHappy"), ("w68", "laugh")], clips=[("pointAt", "w67")])],
    crowds=[crowd(40, [-15, -58, 15, -30], 0, 25, mood="cheer", cheer=0.5)],
    camera=push([1.2, 6.2, -7], [0.6, 4.4, -23], 0.18), shadow={"focus": [0, 0, -22], "extent": 30}, sfx=[pop(67)]))
# 16 — Viertens: Es gibt viele Arten von Kurden.  The four in a row on the street.
FOUR = [("gross", -6.6, 1.45, "dotSmile"), ("klein", -2.2, 0.62, "bigHappy"), ("blond", 2.2, 1.0, "happyArcs"), ("dunkel", 6.6, 1.0, "smug")]
S.append(shot("16_arten", 69,
    actors=[actor(c, [x, 0], 0, [(0, "neutralTalk"), ("w%d" % (76 + i), v)], scale=s) for i, (c, x, s, v) in enumerate(FOUR)],
    crowds=street_crowd(27, walk=0.4, z0=-80, z1=-20),
    camera=push([0, 6.0, 21], [0, 4.0, 0], 0.15), sfx=[snd("transition", at=0, gain=-4)]))
# 17-20 — Große. Kleine. Blondhaarige. Dunkelhaarige.  One quick shot each.
S.append(shot("17_gross", 76, actors=[actor("gross", [0, 0], 0, [(0, "smug"), (10, "bigHappy")], scale=1.6)], crowds=street_crowd(28, walk=0.4),
    camera=push([1.0, 3.0, 11], [0, 6.6, 0], 0.1, fov=50), sfx=[snd("whoosh_short", at=0), pop(76)]))
S.append(shot("18_klein", 77, actors=[actor("klein", [0, 0], 0, [(0, "bigHappy"), (10, "happyArcs")], scale=0.62)], crowds=street_crowd(29, walk=0.4),
    camera=push([0.6, 7.5, 7.0], [0, 2.6, 0], 0.1, fov=45), sfx=[pop(77)]))
S.append(shot("19_blond", 78, actors=[actor("blond", [0, 0], 0, [(0, "happyArcs"), (12, "smug")], clips=[("wave", 4)])], crowds=street_crowd(30, walk=0.4),
    camera=close(0, 0, 0, dist=8.2, side=-1.0), sfx=[pop(78)]))
S.append(shot("20_dunkel", 79, actors=[actor("dunkel", [0, 0], 0, [(0, "smug"), (12, "bigHappy")], clips=[("strokeBeard", 2)])], crowds=street_crowd(31, walk=0.4),
    camera=close(0, 0, 0, dist=8.2, side=1.2), sfx=[pop(79)]))
# 21 — Und dann gibt es mich.  The narrator alone on an empty stretch of road, wide.
S.append(shot("21_mich", 80, actors=[actor("erzaehler", [0, 0], 0, [(0, "blank"), ("w84", "dotSmile")])],
    crowds=[crowd(10, [-16, -120, -10, -60], 90, 32, 0.6, walkDir=0), crowd(10, [10, -120, 16, -60], -90, 33, 0.6, walkDir=0)],
    camera=push([0, 7.5, 26], [0, 3.6, 0], 0.22), sfx=[snd("pop_soft", word=84, gain=-4)]))
# 22 — Ich sehe aus wie gar nichts.  Close-up, deadpan.
S.append(shot("22_nichts", 85, actors=[actor("erzaehler", [0, 0], 0, [(0, "neutralTalk"), ("w89", "deadpan")], talk=[85, 90])],
    crowds=street_crowd(34, walk=0.4), camera=close(0, 0, 0, dist=7.8, side=0.6, amount=0.08), sfx=[snd("click", word=90, gain=-3)]))
# 23 — Und das Wichtigste: Hier kennt jeder jeden.  Busy street: everyone waving at everyone.
S.append(shot("23_jeder_jeden", 91, setParams=TEA,
    actors=[actor("tanzB", [-4, -6], 60, [(0, "bigHappy"), (20, "happyArcs")], clips=[("wave", 4)]),
            actor("gross", [4.5, -10], -60, [(0, "happyArcs"), (16, "bigHappy")], clips=[("wave", 8)], scale=1.3),
            actor("opa", [-6, -16], 40, [(0, "laugh"), (24, "bigHappy")], clips=[("wave", 14)]),
            actor("tanzA", [5, -20], -40, [(0, "bigHappy"), (18, "happyArcs")], clips=[("wave", 2)])],
    crowds=[crowd(60, [-15, -110, 15, -26], 0, 35, 0.5, mood="cheer", cheer=0.3)],
    camera=push([0, 9, 16], [0, 3.6, -12], 0.2), shadow={"focus": [0, 0, -14], "extent": 40}, sfx=[snd("transition", at=0, gain=-5), pop(97)]))
# 24 — Wenn sich zwei Kurden auf der Straße sehen,  Two men walk toward each other on the pavement.
S.append(shot("24_zwei", 98,
    actors=[actor("tanzB", [-13.2, -10.5], 0, [(0, "neutralTalk"), ("w104", "bigHappy")], clips=[("walk", -100)], to=[-12.7, -3.6]),
            actor("dunkel", [-11.8, 7.5], 180, [(0, "neutralTalk"), ("w104", "bigHappy")], clips=[("walk", -100)], to=[-12.3, 0.4])],
    crowds=[crowd(14, [9.5, -60, 16, -14], -90, 46, 0.5, walkDir=0)],
    camera=push([12, 6.2, -1.6], [-12.5, 4.2, -1.6], 0.14), shadow={"focus": [-12, 0, -2], "extent": 26}, sfx=[snd("whoosh_quick", at=0, gain=-4)]))
# 25 — sagt der eine: „Çawa yî, apo?"
S.append(shot("25_cawa", 106,
    actors=[actor("tanzB", [-12.7, -3.6], 0, [(0, "bigHappy"), ("w111", "happyArcs")], talk=[109, 111], clips=[("handOnHeart", "w109")]),
            actor("dunkel", [-12.3, 0.4], 180, [(0, "happyArcs"), ("w110", "neutralTalk")])],
    camera=push([-9.4, 5.4, 4.6], [-12.7, 4.6, -3.6], 0.1, fov=42), shadow={"focus": [-12, 0, -2], "extent": 16}, sfx=[pop(109)]))
# 26 — Und der andere sagt: „Ez baş im, apo."
S.append(shot("26_ez_bas", 112,
    actors=[actor("dunkel", [-12.3, 0.4], 180, [(0, "neutralTalk"), ("w116", "bigHappy"), ("w119", "happyArcs")], talk=[116, 119], clips=[("handOnHeart", "w116")]),
            actor("tanzB", [-12.7, -3.6], 0, [(0, "happyArcs"), ("w117", "bigHappy")])],
    camera=push([-15.0, 5.4, -7.2], [-12.3, 4.6, 0.4], 0.1, fov=42), shadow={"focus": [-12, 0, -2], "extent": 16}, sfx=[pop(116)]))
# 27 — Auch wenn sie sich noch nie gesehen haben.  They part, shrugging: strangers.
S.append(shot("27_nie_gesehen", 120,
    actors=[actor("tanzB", [-12.7, -3.6], 180, [(0, "happyArcs"), ("w126", "blank")], clips=[("walk", -100)], to=[-13.2, -10]),
            actor("dunkel", [-12.3, 0.4], 0, [(0, "happyArcs"), ("w126", "blank")], clips=[("walk", -100)], to=[-11.8, 7])],
    crowds=[crowd(14, [9.5, -60, 16, -14], -90, 47, 0.5, walkDir=0)],
    camera=push([12, 6.2, -1.6], [-12.5, 4.2, -1.6], 0.1, drift=[0, 0.4, 0]), shadow={"focus": [-12, 0, -2], "extent": 26}, sfx=[snd("click", word=126, gain=-3)]))
# 28 — Also übe ich die ganze Nacht vor dem Spiegel.  Night room: over the shoulder toward the mirror, a lamp.
S.append(shot("28_spiegel", 128, set="kitchen", look="INTERIOR_NEUTRAL", setParams=dict(KIT, window={"z": -5.5, "width": 5, "y0": 6.0, "y1": 9.8, "glow": 0.25, "sky": "#1a2444"}), lookOverrides=KITCHEN_NIGHT,
    actors=[actor("erzaehler", [-4, -3.0], 180, [(0, "neutralTalk"), ("w133", "angryTalk")], talk=[128, 136])],
    vfx=[{"type": "props", "items": MIRROR + DESK_LAMP}],
    camera=push([1.0, 5.6, 6.5], [-4.2, 5.3, -10.5], 0.14), shadow={"focus": [-4, 2, -8], "extent": 12},
    sfx=[snd("transition", at=0, gain=-4), snd("clock_tick", at=6, gain=-8)]))
# 29 — Mit einem aufgemalten Bart.  From the mirror: the painted beard, proud.
S.append(shot("29_aufgemalt", 137, set="kitchen", look="INTERIOR_NEUTRAL", setParams=dict(KIT, window={"z": -5.5, "width": 5, "y0": 6.0, "y1": 9.8, "glow": 0.25, "sky": "#1a2444"}), lookOverrides=KITCHEN_NIGHT_MIRROR,
    actors=[actor("erzaehlerBart", [-4, -3.0], 180, [(0, "smug"), ("w140", "bigHappy")], clips=[("strokeBeard", "w139")])],
    vfx=[{"type": "props", "items": DESK_LAMP}],
    camera=close(-4, -3.0, 180, dist=6.8, side=0.6, amount=0.08), shadow={"focus": [-4, 2, -6], "extent": 12}, sfx=[snd("loading_soft", word=138, gain=-6), snd("bell_pop", word=140)]))
# 30, 31 — Çawa yî, apo. Çawa yî, apo.  Practising, two angles.
S.append(shot("30_ueben1", 141, set="kitchen", look="INTERIOR_NEUTRAL", setParams=dict(KIT, window={"z": -5.5, "width": 5, "y0": 6.0, "y1": 9.8, "glow": 0.25, "sky": "#1a2444"}), lookOverrides=KITCHEN_NIGHT_MIRROR,
    actors=[actor("erzaehlerBart", [-4, -3.0], 180, [(0, "eyesClosedTalk"), ("w143", "neutralTalk")], talk=[141, 143], clips=[("handOnHeart", "w141")])],
    vfx=[{"type": "props", "items": DESK_LAMP}],
    camera=close(-4, -3.0, 180, dist=6.8, side=-1.4, amount=0.1), shadow={"focus": [-4, 2, -8], "extent": 12}, sfx=[pop(141, -4)]))
S.append(shot("31_ueben2", 144, set="kitchen", look="INTERIOR_NEUTRAL", setParams=dict(KIT, window={"z": -5.5, "width": 5, "y0": 6.0, "y1": 9.8, "glow": 0.25, "sky": "#1a2444"}), lookOverrides=KITCHEN_NIGHT_MIRROR,
    actors=[actor("erzaehlerBart", [-4, -3.0], 180, [(0, "smug"), ("w146", "happyArcs")], talk=[144, 146], clips=[("pointAt", "w144")])],
    vfx=[{"type": "props", "items": DESK_LAMP}],
    camera=close(-4, -3.0, 180, dist=6.6, side=1.6, amount=0.1), shadow={"focus": [-4, 2, -8], "extent": 12}, sfx=[pop(144, -4)]))
# 32 — Am nächsten Morgen gehe ich raus.  Morning, he walks out onto the street; the camera follows.
S.append(shot("32_morgen", 147, setParams=TEA,
    actors=[actor("erzaehlerBart", [6, 34], 200, [(0, "bigHappy"), ("w151", "smug")], clips=[("walk", -100)], to=[2, 24])],
    crowds=street_crowd(37, walk=0.5, z0=-60, z1=0),
    camera={"fov": 47, "keys": [{"u": 0, "pos": [4, 5.6, 22], "target": [6, 4.0, 34]}, {"u": 1, "pos": [0.5, 5.6, 14], "target": [2, 4.0, 24], "ease": "linear"}]},
    shadow={"focus": [3, 0, 26], "extent": 30}, sfx=[snd("transition", at=0, gain=-4)]))
# 33 — Vor dem Teehaus sitzt ...  The tea house: sign, tables, men with tea.
S.append(shot("33_teehaus", 153, setParams=TEA,
    actors=[actor("onkel", [-12.6, 19.1], 90, [(0, "neutralTalk"), (16, "smug")], clips=[("sit", -60), ("sipTea", 4)], prop="teaGlass", scale=1.35),
            actor("opa", [-14.87, 15.23], 61, [(0, "laugh"), (20, "neutralTalk")], clips=[("sit", -60)]),
            actor("gross", [-12.6, 12.1], 90, [(0, "happyArcs"), (14, "dotSmile")], clips=[("sit", -60), ("sipTea", 10)], prop="teaGlass")],
    camera=push([3, 8.5, 30], [-12.5, 5.0, 14], 0.18), shadow={"focus": [-12, 0, 15], "extent": 24}, sfx=[pop(155)]))
# 34 — ein riesiger Mann mit Schnurrbart.  Low angle, whip in.
S.append(shot("34_riesig", 157, setParams=TEA,
    actors=[actor("onkel", [-12.6, 19.1], 90, [(0, "blank"), ("w161", "smug")], clips=[("sit", -60), ("sipTea", 2)], prop="teaGlass", scale=1.35)],
    camera=whip([-5.4, 3.0, 20.6], [-12.6, 5.6, 19.1], side=6, amount=0.1, fov=46), shadow={"focus": [-12, 0, 18], "extent": 16},
    sfx=[snd("whoosh_air", at=0, gain=-4), pop(161)]))
# 35 — Ich gehe hin und sage  He walks up; over the onkel's shoulder.
S.append(shot("35_hingehen", 162, setParams=TEA,
    actors=[actor("erzaehlerBart", [-2, 22], -113, [(0, "smug"), ("w166", "bigHappy")], clips=[("walk", -100)], to=[-8.0, 19.4]),
            actor("onkel", [-12.6, 19.1], 90, [(0, "blank"), (20, "neutralTalk")], clips=[("sit", -60)], prop="teaGlass", scale=1.35)],
    camera=push([-15.5, 6.6, 22.5], [-6, 4.3, 19.6], 0.12), shadow={"focus": [-9, 0, 19], "extent": 18}))
# 36 — „Çawa yî, apo?"  Loud, proud, close.
S.append(shot("36_cawa_laut", 167, setParams=TEA,
    actors=[actor("erzaehlerBart", [-8.0, 19.4], -90, [(0, "bigHappy"), ("w169", "laugh")], talk=[167, 169], clips=[("handOnHeart", "w167")])],
    crowds=street_crowd(38, walk=0.4, z0=-30, z1=8),
    camera=close(-8.0, 19.4, -90, dist=7.8, side=-1.0, amount=0.06), shadow={"focus": [-8, 0, 19], "extent": 14}, sfx=[pop(167)]))
# 37 — Er stellt seinen Tee ab.  Close on the glass going down.
S.append(shot("37_tee_ab", 170, setParams=TEA,
    actors=[actor("onkel", [-12.6, 19.1], 90, [(0, "blank"), ("w173", "halfLidStare" if False else "blank")], clips=[("sit", -60), ("presentPlate", -30), ("setDown", "w173")], prop="teaGlass", scale=1.35)],
    camera=push([-6.6, 5.6, 22.6], [-12.0, 4.6, 18.9], 0.12, fov=42), shadow={"focus": [-12, 0, 18], "extent": 12}, sfx=[snd("click", word=173, gain=0)]))
# 38 — Die ganze Straße wird still.  Everyone stops and stares.
S.append(shot("38_still", 175, setParams=TEA,
    actors=[actor("erzaehlerBart", [-8.0, 19.4], -90, [(0, "bigHappy"), ("w178", "nervous")]),
            actor("onkel", [-12.6, 19.1], 90, [(0, "blank")], clips=[("sit", -60)], scale=1.35)],
    crowds=[crowd(36, [-6, -40, 15, 10], 270, 39, mood="stunned"), crowd(14, [-16, -30, -10, 4], 0, 40, mood="stunned")],
    camera=push([4, 10, 36], [-8, 3.5, 14], 0.16), shadow={"focus": [-6, 0, 10], "extent": 36},
    sfx=[snd("riser_fear", word=177, gain=-8)]))
# 39 — Er schaut mich lange an.  Extreme close, a slow push.
S.append(shot("39_schaut", 180, setParams=TEA,
    actors=[actor("onkel", [-12.6, 19.1], 90, [(0, "blank"), ("w182", "smug"), ("w184", "blank")], clips=[("sit", -60)], scale=1.35, blink=False, look=[0.0, 0.0])],
    camera=push([-6.8, 5.9, 19.6], [-12.6, 5.6, 19.1], 0.1, fov=38), shadow={"focus": [-12, 0, 18], "extent": 12}))
# 40 — Dann steht er auf und sagt:  He rises: a giant, from below.
S.append(shot("40_steht_auf", 185, setParams=TEA,
    actors=[actor("onkel", [-11.6, 19.1], 90, [(0, "blank"), ("w189", "neutralTalk")], clips=[("standTall", "w186")], scale=1.45)],
    camera=push([-5.0, 2.4, 21.6], [-11.6, 6.4, 19.1], 0.08, fov=50), shadow={"focus": [-11, 0, 18], "extent": 14},
    sfx=[snd("riser", word=191, lead=1.84, gain=-4), snd("whoosh_quick", word=186, gain=-4)]))
# 41 — „Warte mal."
S.append(shot("41_warte", 191, setParams=TEA,
    actors=[actor("onkel", [-11.6, 19.1], 90, [(0, "angryTalk"), ("w192", "hollowShock")], talk=[191, 192], clips=[("pointAt", "w191")], scale=1.45)],
    camera=close(-11.6, 19.1, 90, s=1.45, dist=6.0, side=1.0, amount=0.08), shadow={"focus": [-11, 0, 18], "extent": 14}, sfx=[snd("camera_shutter", word=191, gain=-4)]))
# 42 — „Du bist doch der Sohn von Leyla!"
S.append(shot("42_leyla", 193, setParams=TEA,
    actors=[actor("onkel", [-11.6, 19.1], 90, [(0, "hollowShock"), ("w197", "bigHappy")], talk=[193, 199], clips=[("armsUp", "w199")], scale=1.45),
            actor("erzaehlerBart", [-6.4, 19.4], -90, [(0, "nervous"), ("w199", "hollowShock")])],
    camera=push([-3.0, 6.2, 27.5], [-9.4, 5.2, 19.2], 0.16), shadow={"focus": [-9, 0, 19], "extent": 16}, sfx=[snd("bell_pop", word=199)]))
# 43 — Leyla ist meine Mutter.  Insert: Mum in the kitchen, cooking goşt û birinc (the clue was there all along).
S.append(shot("43_mutter", 200, set="kitchen", look="INTERIOR_NEUTRAL", setParams=KIT_TABLE, lookOverrides=KITCHEN_DAY,
    actors=[actor("leyla", [-6.3, -6.0], 0, [(0, "happyArcs"), ("w202", "bigHappy")], clips=[("wave", "w201")])],
    vfx=[{"type": "props", "items": dish(-8.3, -3.0, big=1.3) + dish(-4.3, -3.0, big=1.3)}, {"type": "steam", "pos": [-6.3, 4.0, -3.0], "count": 24, "spread": 2.0, "rise": 0.03, "size": 0.4, "opacity": 0.3}],
    camera=push([-6.0, 6.2, 8.0], [-6.3, 4.2, -5.0], 0.16), shadow={"focus": [-6, 2, -4], "extent": 14}, sfx=[snd("transition", at=0, gain=-4), pop(202)]))
# 44 — Er ist der Cousin von ihrem Cousin.  The onkel hugs him (arms up), happy.
S.append(shot("44_cousin_cousin", 204, setParams=TEA,
    actors=[actor("onkel", [-10.4, 19.2], 90, [(0, "laugh"), ("w207", "bigHappy")], clips=[("cheerLoop", 0)], scale=1.45),
            actor("erzaehlerBart", [-6.0, 19.4], -90, [(0, "hollowShock"), ("w209", "nervous")])],
    crowds=[crowd(20, [-6, -30, 14, 4], 270, 41, mood="cheer", cheer=0.4)],
    camera=push([-1.0, 6.6, 26], [-8.2, 4.8, 19.3], 0.18), shadow={"focus": [-8, 0, 18], "extent": 20}, sfx=[pop(207), pop(210)]))
# 45 — Ich war die ganze Zeit Kurde.
S.append(shot("45_ganze_zeit", 211, setParams=TEA,
    actors=[actor("erzaehlerBart", [-6.0, 19.4], -90, [(0, "hollowShock"), ("w215", "worried"), ("w216", "bigHappy")])],
    crowds=[crowd(24, [-6, -30, 14, 10], 270, 42, mood="cheer", cheer=0.5)],
    camera=close(-6.0, 19.4, -90, dist=7.8, side=-1.2, amount=0.08), shadow={"focus": [-6, 0, 19], "extent": 14}, sfx=[snd("bell_pop", word=216)]))
# 46 — Keiner hat es mir gesagt.  Deadpan to camera; Mum and the onkel behind him, innocent.
S.append(shot("46_keiner", 217, setParams=TEA,
    actors=[actor("erzaehlerBart", [-6.0, 19.4], 0, [(0, "deadpan"), ("w221", "blank")], talk=[217, 221]),
            actor("onkel", [-10.4, 15.6], 30, [(0, "smug"), (20, "happyArcs")], scale=1.45, look=[0.04, 0]),
            actor("leyla", [-2.4, 15.4], -30, [(0, "smug"), (14, "happyArcs")], clips=[("shrugOut", 10)])],
    camera=push([-5.6, 5.6, 29.5], [-6.0, 4.6, 19.4], 0.12, fov=44), shadow={"focus": [-6, 0, 17], "extent": 16}, sfx=[snd("click", word=221, gain=-3)]))
# 47 — Jetzt habe ich tausend Cousins,  A huge crowd waves at him, high angle.
S.append(shot("47_tausend", 222, setParams=TEA,
    actors=[actor("erzaehlerBart", [0, 4], 0, [(0, "hollowShock"), ("w226", "bigHappy")], clips=[("wave", "w226")])],
    crowds=[crowd(160, [-15, -110, 15, -4], 0, 43, mood="cheer", cheer=0.7)],
    camera={"fov": 50, "keys": [{"u": 0, "pos": [0, 9, 18], "target": [0, 3, -6]}, {"u": 1, "pos": [0, 26, 30], "target": [0, 2, -30], "ease": "easeOutQuad"}]},
    shadow={"focus": [0, 0, -40], "extent": 70}, sfx=[snd("crowd_cheer", word=225, gain=-10), snd("money", word=226, gain=-6)]))
# 48 — jeden Tag eine Hochzeit  He dances in the govend line.
S.append(shot("48_tanzt", 227, setParams=WED,
    actors=govend_line(-22, chars=["tanzA", "erzaehlerBart", "onkel", "leyla", "tanzD"], travel=2.5),
    crowds=[crowd(60, [-15, -58, 15, -32], 0, 44, mood="cheer", cheer=0.6)],
    camera=push([-1, 6.8, -4], [-5.6, 4.4, -22], 0.16), shadow={"focus": [0, 0, -24], "extent": 30}, sfx=[snd("transition", at=0, gain=-5)]))
# 49 — und dreimal am Tag Goşt û birinc.  At the family table, three plates pop in.
S.append(shot("49_dreimal", 231, set="kitchen", look="INTERIOR_NEUTRAL", setParams=KIT_TABLE, lookOverrides=KITCHEN_NOON,
    actors=[actor("erzaehlerBart", [-6.3, -6.0], 0, [(0, "bigHappy"), ("w235", "happyArcs")]),
            actor("leyla", [-10.2, -6.0], 15, [(0, "happyArcs"), ("w233", "bigHappy")]),
            actor("onkel", [-2.0, -6.4], -15, [(0, "laugh"), ("w236", "bigHappy")], scale=1.3)],
    vfx=[{"type": "props", "items": dish(-8.0, -3.0, appear=F(232) - F(231)) + dish(-6.3, -3.0, appear=F(233) - F(231), big=1.2) + dish(-4.4, -3.0, appear=F(234) - F(231))}],
    camera=push([-6.2, 6.4, 9.0], [-6.3, 4.1, -4.5], 0.16), shadow={"focus": [-6, 2, -4], "extent": 14},
    sfx=[snd("transition", at=0, gain=-5), pop(232), pop(233), pop(234)]))
# 50 — Nur der Bart ist noch aufgemalt.  Him next to the 13-year-old with the real beard.
S.append(shot("50_bart", 238,
    actors=[actor("erzaehlerBart", [-2.2, 0], 15, [(0, "smug"), ("w243", "nervous")], clips=[("strokeBeard", "w240")]),
            actor("nachbar", [2.2, 0], -20, [(0, "smug"), ("w242", "laugh")], scale=0.85, look=[-0.04, 0])],
    crowds=street_crowd(45, walk=0.4),
    camera=push([0, 5.2, 11], [0, 4.2, 0], 0.18), sfx=[snd("transition", at=0, gain=-5), pop(243)]))
# 51 — Welches Land soll als Nächstes kommen?  Both wave in front of the tea house.
S.append(shot("51_welches_land", 244, setParams=TEA,
    actors=[actor("erzaehlerBart", [-6.0, 21], 0, [(0, "bigHappy"), ("w248", "happyArcs")], clips=[("wave", "w245")]),
            actor("onkel", [-10.8, 19.5], 20, [(0, "laugh"), ("w247", "bigHappy")], clips=[("wave", "w244")], scale=1.45),
            actor("nachbar", [-2.2, 20], -20, [(0, "happyArcs")], scale=0.85)],
    camera=push([-6, 6.6, 36], [-6.6, 5.0, 19], 0.2), shadow={"focus": [-7, 0, 18], "extent": 20}, sfx=[snd("riser_burst", word=245, gain=-8), pop(249)]))

# ---------------------------------------------------------------- headlines (top keywords, as in Video A)
H = [
    dict(text="JEDER IST KURDE", word=2, until=6, color="#FFFFFF"),
    dict(text="NUR ICH NICHT", word=6, until=9, color="#F7E23C"),
    dict(text="PROTOTYP: KURDE", word=16, until=26, color="#FFFFFF"),
    dict(text="1. BÄRTE", word=26, until=28, color="#FFFFFF"),
    dict(text="13 JAHRE", word=31, until=32, color="#FF9A2E"),
    dict(text="MEHR BART ALS OPA", word=34, until=39, color="#F7E23C"),
    dict(text="2. GOŞT Û BIRINC", word=39, until=43, color="#FFFFFF"),
    dict(text="FRÜHSTÜCK", word=44, until=48, color="#7CE07A"),
    dict(text="MITTAG", word=49, until=53, color="#F7E23C"),
    dict(text="ABENDESSEN?", word=54, until=55, color="#FF9A2E"),
    dict(text="GOŞT Û BIRINC", word=55, until=58, color="#FFFFFF"),
    dict(text="3. HOCHZEITEN", word=58, until=60, color="#FFFFFF"),
    dict(text="JEDEN TAG", word=60, until=63, color="#F7E23C"),
    dict(text="„EIN COUSIN“", word=67, until=69, color="#FF9A2E"),
    dict(text="4. ARTEN VON KURDEN", word=69, until=76, color="#FFFFFF"),
    dict(text="GROSSE", word=76, until=77, color="#F7E23C"),
    dict(text="KLEINE", word=77, until=78, color="#7CE07A"),
    dict(text="BLONDHAARIGE", word=78, until=79, color="#F7E23C"),
    dict(text="DUNKELHAARIGE", word=79, until=80, color="#FF9A2E"),
    dict(text="UND ICH?", word=80, until=85, color="#FFFFFF"),
    dict(text="JEDER KENNT JEDEN", word=94, until=98, color="#F7E23C"),
    dict(text="ÇAWA YÎ, APO?", word=109, until=112, color="#7CE07A"),
    dict(text="EZ BAŞ IM, APO.", word=116, until=120, color="#F7E23C"),
    dict(text="NOCH NIE GESEHEN", word=124, until=128, color="#FFFFFF"),
    dict(text="DIE GANZE NACHT", word=131, until=137, color="#FFFFFF"),
    dict(text="AUFGEMALT", word=139, until=141, color="#FF9A2E"),
    dict(text="ÇAWA YÎ, APO?", word=141, until=147, color="#7CE07A"),
    dict(text="AM NÄCHSTEN MORGEN", word=147, until=153, color="#FFFFFF"),
    dict(text="ÇAYXANE", word=155, until=157, color="#7CE07A"),
    dict(text="RIESIG", word=158, until=162, color="#FF9A2E"),
    dict(text="ÇAWA YÎ, APO?", word=167, until=170, color="#7CE07A"),
    dict(text="STILLE", word=178, until=180, color="#FFFFFF"),
    dict(text="SOHN VON LEYLA?!", word=197, until=200, color="#FF9A2E"),
    dict(text="MEINE MUTTER", word=202, until=204, color="#F7E23C"),
    dict(text="COUSIN VOM COUSIN", word=206, until=211, color="#FFFFFF"),
    dict(text="DIE GANZE ZEIT KURDE", word=213, until=217, color="#F7E23C"),
    dict(text="1000 COUSINS", word=225, until=227, color="#F7E23C"),
    dict(text="JEDEN TAG HOCHZEIT", word=228, until=231, color="#FFFFFF"),
    dict(text="3× GOŞT Û BIRINC", word=232, until=238, color="#FF9A2E"),
    dict(text="AUFGEMALT", word=243, until=244, color="#FF9A2E"),
    dict(text="WELCHES LAND?", word=245, until=None, color="#F7E23C"),
]
for h in H:
    if h["until"] is None: del h["until"]; h["frames"] = 90

# ---------------------------------------------------------------- captions in real Kurmancî spelling
CAP = {}
for i in (40, 45, 50, 55, 235): CAP[i], CAP[i + 1], CAP[i + 2] = "goşt", "û", "birinc"
for i in (109, 141, 144, 167): CAP[i], CAP[i + 1], CAP[i + 2] = "çawa", "yî", "apo"
CAP[116], CAP[117], CAP[118], CAP[119] = "ez", "baş", "im", "apo"

story = {"width": OUT_W, "height": OUT_H, "renderScale": 1.0, "shadowMap": 2048, "audio": "audio/kurden.wav", "names": ["Leyla"], "sfx": [], "captionText": {str(k): v for k, v in CAP.items()},
         "headlines": H, "shots": S}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(S)} shots, {len(H)} headlines")
