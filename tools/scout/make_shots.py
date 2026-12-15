"""Fog Scout window pictures for fogforge.app: tools/screenshots.py with richer made-up data.

usage: python make_shots.py <fog-scout checkout> <out folder> [pages]
Everything runs on bench's throw-away root; no real rounds, names or pings.
"""
import json
import os
import random
import sys
import time

FS = os.path.abspath(sys.argv[1])
OUT = os.path.abspath(sys.argv[2])
PAGES = [p for p in (sys.argv[3] if len(sys.argv) > 3 else "").split(",") if p]
sys.path.insert(0, os.path.join(FS, "tools"))
sys.path.insert(0, FS)
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QPA_FONTDIR", "C:/Windows/Fonts")
os.environ.setdefault("DBDMS_LANG", "en")

import bench          # noqa: E402
import screenshots    # noqa: E402

MAPS = [("coal-tower", "Coal Tower"), ("badham-preschool", "Badham Preschool I"), ("midwich", "Midwich Elementary School"),
        ("ormond", "Mount Ormond Resort"), ("the-game", "The Game"), ("dead-dawg", "Dead Dawg Saloon"),
        ("mothers-dwelling", "Mother's Dwelling"), ("groaning-storehouse", "Groaning Storehouse"),
        ("greenville-square", "Greenville Square"), ("shelter-woods", "Shelter Woods"),
        ("toba-landing", "Toba Landing"), ("eyrie-of-crows", "Eyrie of Crows")]
KILLERS = ["The Nurse", "The Wraith", "The Trapper", "The Spirit", "The Blight", "The Hillbilly", "The Huntress",
           "The Oni", "The Knight", "The Unknown"]
MINE = ["The Nurse", "The Blight", "The Hillbilly", "The Huntress"]
SURVS = ["Meg Thomas", "Claudette Morel", "Dwight Fairfield", "Jake Park", "Nea Karlsson", "Feng Min",
         "Ada Wong", "Leon S. Kennedy", "Yui Kimura", "Jill Valentine"]
REGIONS = [("eu-central-1", 28), ("eu-west-2", 41), ("us-east-1", 96)]


def fill(root: str, n: int = 320):
    rnd = random.Random(11)
    now = time.time()
    rounds, matches = [], []
    times = sorted(rnd.uniform(now - 60 * 86400, now - 86400) for _ in range(n - 8))
    times += [now - 6 * 3600 + k * 2400 for k in range(8)]
    for t in times:
        mid, label = rnd.choice(MAPS)
        role = rnd.choices(["killer", "survivor", ""], [45, 50, 5])[0]
        secs = rnd.uniform(420, 1080)
        region, ping = rnd.choice(REGIONS)
        farming = rnd.random() < 0.04
        killer = rnd.choice(MINE) if role == "killer" else ""
        rounds.append({"t": t, "seconds": secs, "map_id": mid, "map": label, "region": region, "source": "auto",
                       "wait": rnd.uniform(20, 260) if role == "survivor" else rnd.uniform(5, 90), "role": role,
                       "custom": False, "farming": farming, "ping": ping + rnd.uniform(-6, 9), "killer": killer,
                       "load": rnd.uniform(35, 80), "est": rnd.uniform(60, 240)})
        if not role:
            continue
        if len(rounds) > n - 3:           # the newest rounds: not on the stats page yet, read from the survivor list
            ends = ["dead", "hooked", "dead", "healthy"] if role == "killer" else ["healthy", "dead", "injured", "dead"]
            rounds[-1]["hud"] = {"dead": 2, "escaped": 0, "looks": 240, "own": ends[0], "rows": ends}
            continue
        m = {"t": t - 38, "map": label, "role": role, "seconds": secs, "custom": False}
        if role == "killer":
            k = rnd.choices([0, 1, 2, 3, 4], [5, 10, 22, 33, 30])[0]
            opp = [{"role": "survivor", "character": c,
                    "status": "VE_Sacrificed" if j < k else "VE_Escaped", "img": ""}
                   for j, c in enumerate(rnd.sample(SURVS, 4))]
            m.update(character=killer, bp=int(rnd.uniform(18000, 32000)), opp=opp)
        else:
            esc = rnd.random() < 0.46
            opp = [{"role": "killer", "character": rnd.choice(KILLERS), "status": "", "img": ""}] + \
                  [{"role": "survivor", "character": c, "status": rnd.choice(["VE_Escaped", "VE_Sacrificed"]),
                    "img": ""} for c in rnd.sample(SURVS, 3)]
            m.update(character=rnd.choice(SURVS[:4]), bp=int(rnd.uniform(12000, 30000)),
                     status="VE_Escaped" if esc else "VE_Sacrificed", opp=opp)
        matches.append(m)
    with open(os.path.join(root, "rounds.jsonl"), "w", encoding="utf-8") as fh:
        for r in rounds:
            fh.write(json.dumps(r) + "\n")
    with open(os.path.join(root, "official.jsonl"), "w", encoding="utf-8") as fh:
        for m in matches:
            fh.write(json.dumps(m) + "\n")


PINGS = {"eu-central-1": 24, "eu-west-2": 31, "eu-west-1": 38, "us-east-1": 97, "ca-central-1": 102,
         "us-east-2": 108, "us-west-2": 158, "us-west-1": 162, "sa-east-1": 205, "ap-south-1": 148,
         "ap-southeast-1": 182, "ap-east-1": 219, "ap-northeast-1": 241, "ap-northeast-2": 262, "ap-southeast-2": 291}
ALLOWED = ("eu-central-1", "eu-west-2")
KILLER_IDS = {"The Nurse": "nurse", "The Blight": "blight", "The Hillbilly": "hillbilly", "The Huntress": "huntress"}


def fake_net():
    """No real ping and never the real hosts file: Frankfurt and London allowed, made-up pings."""
    from fogscout import hostsedit, regions
    block = [h for c, _n, _g in regions.REGIONS if c not in ALLOWED for h in hostsedit.hosts_for(c)]
    text = hostsedit.build("127.0.0.1 localhost\r\n", block)
    hostsedit.read_text = lambda path=None: text
    regions.measure_all = lambda codes=None, workers=8: {
        c: {"ms": float(PINGS[c]), "how": "tcp", "ip": "", "error": ""} for c in (codes or PINGS)}


def fake_pc(game=None):
    """Never this PC's values: system values are Fog Scout's own samples, and no DBD window is looked up
    (``game`` = a made-up one; None = none, the overlay page then shows its 21:9 example)."""
    from fogscout import app as app_mod, preview, sysinfo
    mon = next(c for c in vars(sysinfo).values() if isinstance(c, type) and "Monitor" in c.__name__)
    mon.snapshot = property(lambda self: preview.sample_snapshot(), lambda self, value: None)
    app_mod.find_game_window = lambda known=None: game


def fake_recordings(folder: str):
    """Index of 14 recorded rounds and 6 clips with sizes like real ones; the files themselves are tiny."""
    from fogscout import obsrec
    rnd = random.Random(5)
    os.makedirs(os.path.join(folder, obsrec.CLIPS_DIR), exist_ok=True)
    rounds = [json.loads(l) for l in open(os.path.join(ROOT_DIR, "rounds.jsonl"), encoding="utf-8")]
    rounds = [r for r in rounds if r["role"]][-14:]
    recs, clips = [], []
    for i, r in enumerate(rounds):
        killer = KILLER_IDS.get(r["killer"], "")
        name = obsrec.file_name(r["t"], r["map"], r["killer"].replace("The ", "") or "Survivor", ".mkv")
        open(os.path.join(folder, name), "wb").write(b"\0" * 64)
        recs.append(obsrec.Recording(t=r["t"], file=name, map_id=r["map_id"], label=r["map"], role=r["role"],
                                     killer=killer, end=r["t"] + r["seconds"],
                                     size=int(r["seconds"] * rnd.uniform(1.6e6, 2.1e6)),
                                     marks=[rnd.uniform(60, r["seconds"] - 30)] if i % 3 == 0 else [],
                                     keep=i in (3, 9)))
    obsrec.save_index(folder, recs)
    for i, r in enumerate(rounds[-6:]):
        name = f"{time.strftime('%Y-%m-%d %H-%M', time.localtime(r['t'] + 300))} {r['map']} (Clip).mp4"
        open(os.path.join(folder, obsrec.CLIPS_DIR, name), "wb").write(b"\0" * 64)
        clips.append(obsrec.Clip(file=name, t=r["t"] + 300, kind="clip", source=r["t"], map_id=r["map_id"],
                                 label=r["map"], role=r["role"], seconds=rnd.uniform(20, 75),
                                 size=int(rnd.uniform(30e6, 120e6))))
    obsrec.save_clips(os.path.join(folder, obsrec.CLIPS_DIR), clips)


ROOT_DIR = ""


def main():
    global ROOT_DIR
    root = ROOT_DIR = bench._root(rounds=1)
    fill(root)
    rec = os.environ.get("SHOTS_REC", "")
    if rec:
        fake_recordings(rec)
    fake_net()
    fake_pc()
    path = os.path.join(root, "settings.json")
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    data.update(dark_mode=True, ui_zoom=1.0, ui_language="en", rounds_view="list")
    ov = data.setdefault("overlay", {})
    ov.update(show_timers=True, show_duel=True, hook_row=True, timers_auto_unhook=True, chase_stop_on_down=True)
    if rec:
        data.update(rec_on=True, rec_folder=rec)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh)
    from PySide6.QtWidgets import QApplication
    from fogscout.app import App
    app = App(root, simulate=os.path.join(root, "sim"))
    app.qt.resize(1560, 1180)

    def pump(seconds):
        end = time.time() + seconds
        while time.time() < end:
            QApplication.instance().processEvents()
            app._poll()
            time.sleep(0.02)
    now = time.time()
    if hasattr(app, "_timer_board"):
        app._timer_board.start(0, 60, now - 21)
        app._timer_board.start(1, 40, now - 9)
    if hasattr(app, "_chase"):
        c = app._chase
        c.times, c.score, c.result, c.side = [47.6, 39.2], [3, 1], 0, 0
    app.qt.show()
    app.qt.build_all()
    for key in ("maps", "recordings", "server"):
        app.qt.show_page(key)
        pump(3)
    if hasattr(app, "srv_measure"):
        app.srv_measure()
        pump(2)
    if hasattr(app, "_calc_example"):
        app._calc_example()
        pump(1)
    files = screenshots.shoot(app, OUT, PAGES or None, settle=lambda: pump(0.3))
    app.quit()
    print(f"{len(files)} pictures in {OUT}")


if __name__ == "__main__":
    main()
