"""Application : instance unique, lecture des réponses et icône près de l'horloge."""

import ctypes
import os
import subprocess
import threading
import traceback

from . import autostart, config
from .config import log

_mutex = None                        # gardé ouvert pendant toute la vie du programme


def _first_instance():
    global _mutex
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateMutexW.restype = ctypes.c_void_p
    _mutex = k32.CreateMutexW(None, False, "Local\\MurmureLeger-instance-unique")
    return ctypes.get_last_error() != 183        # ERROR_ALREADY_EXISTS


def _message(text):
    ctypes.windll.user32.MessageBoxW(None, text, "Murmure léger", 0x40)


def _icon_image(active):
    from PIL import Image, ImageDraw
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((2, 2, 62, 62), fill=(33, 120, 215, 255) if active else (130, 130, 130, 255))
    d.polygon([(13, 26), (21, 26), (32, 16), (32, 48), (21, 38), (13, 38)], fill="white")
    if active:                       # ondes sonores à droite du haut-parleur
        d.arc((26, 22, 44, 42), -55, 55, fill="white", width=4)
        d.arc((20, 13, 54, 51), -55, 55, fill="white", width=4)
    return img


def _run():
    import pystray
    from .reader import Reader

    config.trim_log()
    reader = Reader(config.load())
    icon = pystray.Icon("murmure-leger", _icon_image(True))
    settings_open = threading.Lock()

    def refresh():
        on = reader.cfg["enabled"]
        icon.icon = _icon_image(on)
        icon.title = f"Murmure léger - lecture {'active' if on else 'inactive'}"
        icon.update_menu()

    def toggle_reading(*_):
        reader.update_config(config.update(enabled=not reader.cfg["enabled"]))
        refresh()

    def open_settings(*_):
        # La fenêtre vit dans un programme séparé : tkinter et l'icône demandent
        # chacun le fil principal.
        def work():
            if not settings_open.acquire(blocking=False):
                return
            try:
                subprocess.run(autostart.command("--settings"), check=False)
                reader.update_config(config.load())
                refresh()
            except Exception as e:  # noqa: BLE001
                log(f"[réglages] {e}")
            finally:
                settings_open.release()
        threading.Thread(target=work, daemon=True).start()

    def toggle_autostart(*_):
        if autostart.is_enabled():
            autostart.disable()
        else:
            autostart.enable()

    item = pystray.MenuItem
    icon.menu = pystray.Menu(
        item("Lire les réponses de Claude", toggle_reading,
             checked=lambda _: reader.cfg["enabled"]),
        item("Couper la voix", lambda *_: reader.stop()),
        pystray.Menu.SEPARATOR,
        item("Réglages...", open_settings, default=True),
        item("Démarrer avec Windows", toggle_autostart,
             checked=lambda _: autostart.is_enabled()),
        item("Ouvrir le journal", lambda *_: os.startfile(config.LOG_PATH)),
        pystray.Menu.SEPARATOR,
        item("Quitter", lambda *_: icon.stop()),
    )
    reader.on_reload = refresh
    reader.start()
    refresh()
    icon.run()
    os._exit(0)                      # « Quitter » : arrêt immédiat, même pendant une lecture


def main():
    if not _first_instance():
        _message("Murmure léger est déjà lancé.\nSon icône se trouve près de l'horloge.")
        return
    try:
        _run()
    except Exception:  # noqa: BLE001
        log("[arrêt] " + traceback.format_exc())
        _message(f"Murmure léger s'est arrêté sur une erreur.\nJournal : {config.LOG_PATH}")
