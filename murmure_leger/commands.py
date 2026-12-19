"""Commandes sans fenêtre, utilisées par l'installation automatique.

  MurmureLeger.exe --demarrage-auto            lance l'application avec Windows
  MurmureLeger.exe --cle-azure francecentral   enregistre la clé Azure du presse-papiers

Le code de sortie vaut 0 en cas de succès. Le détail est dans le journal, sans la clé.
"""

import re
import sys

from . import autostart, config, voices
from .config import log


def _clipboard(clear=False):
    import tkinter as tk
    root = tk.Tk()
    root.withdraw()
    try:
        if clear:
            root.clipboard_clear()
            root.update()
            return ""
        return root.clipboard_get().strip()
    except tk.TclError:              # presse-papiers vide ou sans texte
        return ""
    finally:
        root.destroy()


def set_azure_key(region):
    """Lit la clé dans le presse-papiers, l'essaie, l'enregistre, puis vide le presse-papiers."""
    key = _clipboard()
    if not re.fullmatch(r"[A-Za-z0-9]{32,128}", key):
        log("[clé] le presse-papiers ne contient pas une clé Azure")
        return 2
    cfg = config.load()
    try:
        size = sum(len(b) for _, b in voices.azure_pcm(
            "Essai.", cfg["azure_voice"], cfg["rate"], key, region))
        if not size:
            raise RuntimeError("aucun son reçu")
    except Exception as e:  # noqa: BLE001
        log(f"[clé] refusée par Azure, région {region} : {e}")
        return 3
    config.set_azure_key(key)
    config.update(azure_region=region)
    _clipboard(clear=True)
    log(f"[clé] acceptée par Azure et enregistrée, région {region}")
    return 0


def main():
    args = sys.argv[1:]
    try:
        if args[0] == "--demarrage-auto":
            autostart.enable()
            code = 0
        elif args[0] == "--cle-azure":
            code = set_azure_key(args[1] if len(args) > 1 else config.load()["azure_region"])
        else:
            log(f"[commande] inconnue : {args[0]}")
            code = 1
    except Exception as e:  # noqa: BLE001
        log(f"[commande] échec : {e}")
        code = 1
    sys.exit(code)
