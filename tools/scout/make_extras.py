"""More Fog Scout pictures for fogforge.app: the overlay in its own window and on a second screen, the resolution
presets, the connection guide, the charts card and the clip editor – the real program code with made-up data.

usage: python make_extras.py <fog-scout checkout> <out folder> <game picture without overlay text> [parts]
parts: comma list of sizes,presets,stage,screen,guide,charts,editor (default: all)
The game picture is img/match-mothers-dwelling.webp; only its 16:9 middle is used. Nothing is put on this PC's
screen: every overlay window lies far off the desktop, no DBD window and no real monitor is looked up.
"""
import json
import os
import sys
import time

import make_shots as ms   # sets up the paths, offscreen Qt and English (same arguments: checkout, out folder)

GAME = os.path.abspath(sys.argv[3])
PARTS = [p for p in (sys.argv[4] if len(sys.argv) > 4 else "").split(",") if p]
OUT = ms.OUT
FAR = -30000
BG = (20, 25, 25)


def want(part):
    return not PARTS or part in PARTS


def game_16_9():
    from PIL import Image
    im = Image.open(GAME).convert("RGB")
    w = round(im.height * 16 / 9)
    x = (im.width - w) // 2
    return im.crop((x, 0, x + w, im.height))


def make_app(overlay, **top):
    import bench
    root = ms.ROOT_DIR = bench._root(rounds=1)
    ms.fill(root)
    ms.fake_net()
    path = os.path.join(root, "settings.json")
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    data.update(dark_mode=True, ui_zoom=1.0, ui_language="en", **top)
    data.setdefault("overlay", {}).update(overlay)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh)
    from fogscout.app import App
    app = App(root, simulate=os.path.join(root, "sim"))
    app.qt.resize(1560, 1180)
    return app


def pump(app, seconds):
    from PySide6.QtWidgets import QApplication
    end = time.time() + seconds
    while time.time() < end:
        QApplication.instance().processEvents()
        if app is not None:
            app._poll()
        time.sleep(0.02)


def fake_game(w, h):
    from fogscout.capture import GameWindow
    r = (FAR, FAR, w, h)
    ms.fake_pc(GameWindow(0, "DeadByDaylight", *r, client=r, outer=r, window=r, monitor=r))


def fill_round(app):
    """A round under way: map, timers and 1v1 clock with made-up values."""
    now = time.time()
    app._timer_board.start(0, 60, now - 21)
    app._timer_board.start(1, 40, now - 9)
    c = app._chase
    c.times, c.score, c.result, c.side = [47.6, 39.2], [3, 1], 0, 0
    round_clock(app)


def round_clock(app, seconds=207):
    app.round.start(time.time() - seconds)


def presets():
    """The overlay preview in a 1920×1080 and a 3440×1440 window, each with its own preset taken by itself."""
    from PIL import Image
    pics = []
    for w, h in ((1920, 1080), (3440, 1440)):
        fake_game(w, h)
        app = make_app({"show_timers": True})
        app.qt.show()
        app.qt.build_all()
        app.qt.show_page("overlay")
        pump(app, 4)
        from fogscout.qt_preview import PreviewView
        view = max((v for v in app.qt.findChildren(PreviewView) if v.isVisible()), key=lambda v: v.width())
        path = os.path.join(OUT, f"preview-{h}.png")
        view.grab().save(path)
        im = Image.open(path).convert("RGB")
        pw = min(im.width, round(im.height * w / h))        # only the DBD window itself, without the room around it
        ph = min(im.height, round(pw * h / w))
        x, y = (im.width - pw) // 2, (im.height - ph) // 2
        pics.append(im.crop((x, y, x + pw, y + ph)))
        app.quit()
    h, pad, gap = 560, 36, 36
    pics = [p.resize((round(h * p.width / p.height), h), Image.LANCZOS) for p in pics]
    sheet = Image.new("RGB", (sum(p.width for p in pics) + gap + 2 * pad, h + 2 * pad), BG)
    x = pad
    for p in pics:
        sheet.paste(p, (x, pad))
        x += p.width + gap
    sheet.save(os.path.join(OUT, "presets.png"))


def sizes():
    """Three maps in a 1920×1080 window with "Every map the same size", and the last one without its name."""
    from PIL import Image
    fake_game(1920, 1080)
    app = make_app({"fade": False, "anchor": "top-left", "height": 0.3, "same_size": True, "info_pos": "inside"},
                   layout_auto_preset=False)
    pics = []
    for mid, title in (("coal-tower", True), ("dead-dawg-saloon", True), ("mothers-dwelling", True),
                       ("mothers-dwelling", False)):
        app.name_show_var.set(title)
        app._overlay_flags_changed()
        assert mid in app.catalog.maps, mid   # show_map skips an unknown map without a word
        app.show_map(mid, 1, "auto")
        app.test_overlay() if time.time() >= getattr(app, "_force_until", 0) else None
        round_clock(app)
        pump(app, 2)
        pics.append(app.overlay.picture().copy())
        print(mid, title, pics[-1].size)
    app.quit()
    pad, gap = 48, 48
    h = max(p.height for p in pics)
    sheet = Image.new("RGBA", (sum(p.width for p in pics) + gap * 3 + 2 * pad, h + 2 * pad), BG + (255,))
    x = pad
    for p in pics:
        sheet.alpha_composite(p, (x, pad))
        x += p.width + gap
    sheet.convert("RGB").save(os.path.join(OUT, "map-sizes.png"))


def stage():
    """Every element in a window of its own."""
    fake_game(3440, 1440)
    app = make_app({"map_screen": "window", "fade": False, "show_timers": True, "hook_row": True, "show_duel": True,
                    "timers_auto_unhook": True, "show_today": True})
    app.show_map("coal-tower", 1, "auto")
    fill_round(app)
    app.test_overlay()
    pump(app, 1)
    app._stage.resize(1000, 900)
    pump(app, 5)
    app._stage.grab().save(os.path.join(OUT, "own-window.png"))
    print("own window:", app._stage.shown_items())
    app.quit()


def screen():
    """The map with its lines as Fog Scout draws it for a second screen of 1920×1080 (map and screen size only)."""
    from PIL import Image
    from fogscout import app_place
    fake_game(2560, 1440)
    app_place.monitors = lambda: [(FAR, FAR, 2560, 1440), (FAR + 2560, FAR, 1920, 1080)]
    app = make_app({"map_screen": "2", "fade": False})
    app.show_map("mothers-dwelling", 1, "auto")
    round_clock(app)
    app.test_overlay()
    pump(app, 4)
    x, y, w, h = app._last_place
    pic = app.overlay.picture() if hasattr(app.overlay, "picture") else app.overlay.win.picture()
    print("second screen:", (x - FAR - 2560, y - FAR, w, h), pic.size)
    second = Image.new("RGB", (1920, 1080), (9, 11, 13))
    second.paste(pic, (x - FAR - 2560, y - FAR), pic)
    app.quit()
    # the two screens side by side: the game on the left, the map on the right, both with a plain dark rim
    rim, gap, pad = 10, 34, 40
    h1 = 620
    w1 = round(h1 * 16 / 9)
    sheet = Image.new("RGB", (2 * pad + 2 * (w1 + 2 * rim) + gap, 2 * pad + h1 + 2 * rim), BG)
    for i, im in enumerate((game_16_9(), second)):
        x0 = pad + i * (w1 + 2 * rim + gap)
        sheet.paste((52, 60, 64), (x0, pad, x0 + w1 + 2 * rim, pad + h1 + 2 * rim))
        sheet.paste(im.resize((w1, h1), Image.LANCZOS), (x0 + rim, pad + rim))
    sheet.save(os.path.join(OUT, "second-screen.png"))


def guide():
    """The window that walks through a connection."""
    fake_game(3440, 1440)
    app = make_app({})
    app.qt.show()
    app.qt.build_all()
    app.qt.show_page("settings")
    pump(app, 1)
    for key in ("obs", "spotify", "youtube", "discord", "claude"):
        app._guide_open(key)
        pump(app, 1.2)
        dlg = list(app.qt.dialogs.values())[-1]
        path = os.path.join(OUT, f"guide-{key}.png")
        dlg.grab().save(path)
        from PIL import Image, ImageChops
        im = Image.open(path).convert("RGB")                # without the empty room below the buttons
        box = ImageChops.difference(im, Image.new("RGB", im.size, im.getpixel((2, im.height - 3)))).getbbox()
        im.crop((0, 0, im.width, min(im.height, box[3] + 20))).save(path)
    app.quit()


def charts():
    """The charts card in both densities."""
    from PIL import Image
    from fogscout import charts as ch, i18n
    i18n.set_language("en")
    from fogscout.skin import accent_rgba
    big = ch.draw([ch.sample(k) for k in ("ping", "score", "kills")], 460, ch.Look(accent=accent_rgba(None)))
    small = ch.draw([ch.sample(k) for k in ("time", "form", "map", "bp", "fps", "gpu")], 460,
                    ch.Look(accent=accent_rgba(None), dense=True))
    pad, gap = 48, 48
    h = max(big.height, small.height)
    sheet = Image.new("RGBA", (big.width + small.width + gap + 2 * pad, h + 2 * pad), BG + (255,))
    sheet.alpha_composite(big, (pad, pad + (h - big.height) // 2))
    sheet.alpha_composite(small, (pad + big.width + gap, pad + (h - small.height) // 2))
    sheet.convert("RGB").save(os.path.join(OUT, "charts-card.png"))


EVENTS = [(14, "hit", 2), (19, "down", 2), (24, "chase", 2), (31, "hook", 2), (52, "unhook", 2), (58, "hit", 4),
          (63, "down", 4), (71, "hook", 4), (88, "unhook", 4), (96, "hit", 1), (104, "down", 1), (112, "hook", 1),
          (133, "hit", 3), (141, "down", 3), (149, "hook", 3), (163, "gone", 1)]


def editor():
    """The big clip editor on made-up recordings (a slow pan over game pictures) with made-up game events."""
    import subprocess
    import tempfile
    from types import SimpleNamespace
    from fogscout import moments, obsrec
    from PIL import Image
    folder = os.path.join(os.environ.get("SHOTS_REC") or tempfile.mkdtemp(prefix="fogscout-editor-"), "Editor")
    os.makedirs(os.path.join(folder, obsrec.CLIPS_DIR), exist_ok=True)
    recs, now = [], time.time()
    for i, (stem, label, who, killer, secs) in enumerate((
            ("match-mothers-dwelling", "Mother's Dwelling", "Survivor", "", 180),
            ("match-dead-dawg", "Dead Dawg Saloon", "Survivor", "", 40),
            ("match-greenville-square", "Greenville Square", "Survivor", "", 40),
            ("match-groaning-storehouse", "Groaning Storehouse", "Survivor", "", 40))):
        src = Image.open(os.path.join(os.path.dirname(GAME), stem + ".webp")).convert("RGB")
        w = round(src.height * 16 / 9)
        x = (src.width - w) // 2
        still = os.path.join(folder, f"still{i}.png")
        src.crop((x, 0, x + w, src.height)).resize((1920, 1080)).save(still)
        t = now - 3600 - i * 1500
        name = obsrec.file_name(t, label, who, ".mp4")
        video = os.path.join(folder, name)
        subprocess.run([obsrec.ffmpeg_exe(), "-y", "-loglevel", "error", "-loop", "1", "-i", still, "-f", "lavfi",
                        "-i", "anoisesrc=a=0.15:c=brown:r=48000,tremolo=f=0.11:d=0.9", "-t", str(secs), "-r", "30",
                        "-vf", "scale=1998:1124,crop=1920:1080:x='39+36*sin(t/9)':y='22+20*sin(t/7)',format=yuv420p",
                        "-c:v", "libx264", "-preset", "veryfast", "-g", "60", "-c:a", "aac", video], check=True)
        os.remove(still)
        recs.append(obsrec.Recording(t=t, file=name, map_id="", label=label, role="survivor", killer=killer,
                                     end=t + secs, size=os.path.getsize(video), marks=[], keep=False))
    with open(os.path.join(folder, recs[0].file) + moments.EVENTS_SUFFIX, "wb") as fh:
        fh.write(moments.dump_game(EVENTS))
    obsrec.save_index(folder, recs)
    ms.fake_pc()
    app = make_app({}, rec_on=True, rec_folder=folder, clip_sound=False)
    app.qt.show()
    pump(app, 3)
    app._editor_open(SimpleNamespace(kind="round", path=os.path.join(folder, recs[0].file), round_t=recs[0].t,
                                     name=recs[0].label, marks=[]))
    win = app._clip_windows[-1]
    win.resize(1560, 1000)
    pump(app, 12)
    win.goto(71)
    pump(app, 3)
    print("events in the list:", win.game_list.count())
    from PySide6.QtWidgets import QScrollArea
    for sa in win.findChildren(QScrollArea):
        if sa.isAncestorOf(win.game_list):
            sa.ensureWidgetVisible(win.game_legend, 0, 10)
    for row in range(win.game_list.count()):
        if win.game_list.item(row).text().startswith("1:11"):
            win.game_list.setCurrentRow(row)
    pump(app, 1)
    win.grab().save(os.path.join(OUT, "clip-editor.png"))
    win.close()
    app.quit()


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for part in (sizes, presets, stage, screen, guide, charts, editor):
        if want(part.__name__):
            print("--", part.__name__)
            part()
