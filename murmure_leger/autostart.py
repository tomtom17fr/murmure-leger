"""Démarrage avec Windows : un petit lanceur dans le dossier Démarrage."""

import os
import sys

LINK = os.path.join(os.environ.get("APPDATA", ""), "Microsoft", "Windows",
                    "Start Menu", "Programs", "Startup", "MurmureLeger.vbs")


def command(*args):
    """Commande qui relance cette application (exécutable ou code source)."""
    if getattr(sys, "frozen", False):
        return [sys.executable, *args]
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    pythonw = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
    return [pythonw, os.path.join(root, "run.pyw"), *args]


def is_enabled():
    return os.path.exists(LINK)


def enable():
    cmd = " ".join(f'""{part}""' for part in command())
    with open(LINK, "w", encoding="utf-16") as fh:      # UTF-16 : accents admis dans le chemin
        fh.write(f'CreateObject("WScript.Shell").Run "{cmd}", 0, False\n')


def disable():
    if is_enabled():
        os.remove(LINK)
