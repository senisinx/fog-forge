"""The timers card and the 1v1 board of Fog Scout, drawn by its own code with made-up values (like img/score.webp).

usage: python draw_cards.py <fog-scout checkout> <out folder>
"""
import copy
import os
import sys

FS, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
sys.path.insert(0, FS)
os.environ["DBDMS_LANG"] = "en"
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.makedirs(OUT, exist_ok=True)

from PySide6.QtWidgets import QApplication   # noqa: E402  (some drawing helpers want a Qt application)
QApplication([])

from fogscout import config, i18n, timers, duel, app_timers   # noqa: E402
i18n.set_language("en")
from fogscout.skin import accent_rgba   # noqa: E402

o = copy.deepcopy(config.DEFAULTS["overlay"])
o.update(show_timers=True, hook_row=True, timers_look="classic", timers_backdrop=True)
accent = accent_rgba(None)
now = 1000.0

# timers: 8 s after an unhook – all four started together, each with its own length (perkdata.json)
board = timers.TimerBoard()
ids = timers.slots(o)
for i, sid in enumerate(ids):
    if sid:
        board.start(i, timers.presets()[sid].seconds, now - 8)
items = timers.rows(o, board, now) + [timers.hook_row((1, 2, 0, 2), ("injured", "hooked", "healthy", "dead"))]
pic = app_timers.picture(o, items, 2160, 900, accent)

# 1v1: three pairs to one, the last pair won by ME
chase = timers.Chase()
chase.times, chase.score, chase.result = [47.6, 39.2], [3, 1], 0
board_pic = duel.picture(chase, now, 150, accent, labels=("ME", "RIVAL"))

# each on the page's background, like img/score.webp
from PIL import Image


def on_page(im, name, pad=56):
    sheet = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (20, 25, 25, 255))
    sheet.alpha_composite(im, (pad, pad))
    sheet.convert("RGB").save(os.path.join(OUT, name + ".png"))
    print(name, sheet.size)


on_page(pic, "timer-card")
on_page(board_pic, "duel-board")
