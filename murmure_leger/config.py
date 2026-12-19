"""Réglages (config.json), journal et clé Azure.

Les fichiers vivent dans %APPDATA%\\MurmureLeger : une nouvelle génération de
l'exécutable ne les efface pas. La clé Azure est rangée dans le Gestionnaire
d'identification Windows, pas dans un fichier.
"""

import json
import os
import time

DATA_DIR = os.path.join(
    os.environ.get("APPDATA") or os.path.expanduser("~"), "MurmureLeger")
CONFIG_PATH = os.path.join(DATA_DIR, "config.json")
LOG_PATH = os.path.join(DATA_DIR, "murmure-leger.log")
LOG_MAX = 1_000_000                  # octets ; au-delà, le journal repart de zéro au lancement

KEY_SERVICE = "MurmureLeger"
KEY_USER = "azure_speech_key"

DEFAULTS = {
    "enabled": True,                 # lecture des réponses de Claude
    "esc_stops": True,               # Échap coupe la lecture en cours
    "rate": 20,                      # vitesse, en % d'écart avec la vitesse normale
    "windows_voice": "Microsoft Paul",
    "azure_voice": "fr-FR-HenriNeural",
    "azure_region": "francecentral",  # région de la ressource Azure Speech de la clé
}
RATE_MIN, RATE_MAX = -50, 100


def load():
    cfg = dict(DEFAULTS)
    try:
        with open(CONFIG_PATH, encoding="utf-8") as fh:
            user = json.load(fh)
        cfg.update({k: v for k, v in user.items()
                    if k in DEFAULTS and type(v) is type(DEFAULTS[k])})
    except FileNotFoundError:
        pass
    except Exception as e:  # noqa: BLE001
        log(f"[config] fichier illisible, réglages par défaut : {e}")
    cfg["rate"] = max(RATE_MIN, min(RATE_MAX, cfg["rate"]))
    return cfg


def update(**changes):
    """Modifie seulement les réglages donnés et renvoie la configuration complète."""
    cfg = load()
    cfg.update(changes)
    os.makedirs(DATA_DIR, exist_ok=True)
    tmp = CONFIG_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(cfg, fh, indent=2, ensure_ascii=False)
    os.replace(tmp, CONFIG_PATH)
    return cfg


def stamp():
    """Date de modification du fichier de réglages (0 s'il n'existe pas)."""
    try:
        return os.stat(CONFIG_PATH).st_mtime_ns
    except OSError:
        return 0


def get_azure_key():
    """Clé Azure enregistrée, ou chaîne vide."""
    try:
        import keyring
        return keyring.get_password(KEY_SERVICE, KEY_USER) or ""
    except Exception as e:  # noqa: BLE001
        log(f"[config] Gestionnaire d'identification indisponible : {e}")
        return ""


def set_azure_key(key):
    """Enregistre la clé ; une clé vide efface celle qui existe."""
    import keyring
    if key:
        keyring.set_password(KEY_SERVICE, KEY_USER, key)
    elif keyring.get_password(KEY_SERVICE, KEY_USER):
        keyring.delete_password(KEY_SERVICE, KEY_USER)


def trim_log():
    try:
        if os.path.getsize(LOG_PATH) > LOG_MAX:
            os.remove(LOG_PATH)
    except OSError:
        pass


def log(msg):
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(LOG_PATH, "a", encoding="utf-8") as fh:
            fh.write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")
    except OSError:
        pass
