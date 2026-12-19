"""Lecture à voix haute des réponses de Claude Code.

Claude Code écrit chaque conversation dans un fichier .jsonl. Toutes les
conversations sont suivies en parallèle. Dans chaque nouveau message de Claude,
le dernier bloc de lignes consécutives commençant par 🔊 est lu. Un message sans
ligne 🔊 n'est pas lu.

Trois fils : suivi des fichiers -> synthèse -> lecture audio. Chaque réponse
porte un numéro ; couper la voix annule tous les numéros déjà attribués.
"""

import ctypes
import glob
import json
import os
import queue
import re
import threading
import time
from datetime import datetime

from . import config, voices
from .config import log

SPEAKER = "\U0001F50A"               # emoji haut-parleur
CLAUDE_DIR = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(
    os.path.expanduser("~"), ".claude")
PROJECTS = os.path.join(CLAUDE_DIR, "projects")
MAX_AGE = 60                         # s ; un message plus ancien n'est pas lu
POLL = 0.4                           # s entre deux relevés des fichiers
AZURE_RETRY = 60                     # s pendant lesquelles Windows remplace Azure après un échec
CHUNK = 160                          # caractères visés par envoi à la synthèse
VK_ESCAPE = 0x1B
_MARKS = re.compile(r"[*_`]+")       # mise en forme markdown, à ne pas prononcer
_ABORT = object()                    # ordre donné au lecteur : couper net


def extract_phrases(text):
    """Phrases du dernier bloc de lignes 🔊 (liste vide si aucun)."""
    last, current = [], None
    for line in text.splitlines():
        line = line.strip()
        if line.startswith(SPEAKER):
            if current is None:
                current = last = []
            phrase = _MARKS.sub("", line[len(SPEAKER):].lstrip("\ufe0f")).strip()
            if phrase:
                current.append(phrase)
        else:
            current = None
    return last


def group_phrases(phrases):
    """La 1re phrase part seule (son rapide), les suivantes sont regroupées."""
    chunks, buf = phrases[:1], ""
    for p in phrases[1:]:
        buf = f"{buf} {p}".strip()
        if len(buf) >= CHUNK:
            chunks.append(buf)
            buf = ""
    if buf:
        chunks.append(buf)
    return chunks


def is_recent(stamp):
    """Faux pour un message ancien (historique recopié dans un nouveau fichier)."""
    try:
        sent = datetime.fromisoformat(stamp.replace("Z", "+00:00")).timestamp()
    except (AttributeError, ValueError):
        return True
    return time.time() - sent < MAX_AGE


class Reader:
    def __init__(self, cfg):
        self._text_q = queue.Queue()  # (numéro, texte) ; texte None = fin de réponse
        self._pcm_q = queue.Queue()   # (numéro, fréquence, bloc) ; bloc None = fin de réponse
        self._epoch = 0
        self._cancelled = 0           # les numéros <= à celui-ci sont annulés
        self.on_reload = lambda: None  # appelé après un changement fait hors de ce programme
        self.update_config(cfg)

    def update_config(self, cfg):
        self._stamp = config.stamp()
        self.cfg = cfg
        self._key = config.get_azure_key()
        self._azure_after = 0.0       # heure à partir de laquelle Azure peut resservir
        if not cfg["enabled"]:
            self.stop()

    def start(self):
        for target in (self._synth_loop, self._play_loop, self._watch_loop, self._esc_loop):
            threading.Thread(target=target, daemon=True).start()
        log(f"[lecture] démarrée, voix {'Azure' if self._key else 'Windows'}, "
            f"lecture {'active' if self.cfg['enabled'] else 'inactive'}")

    def stop(self):
        """Coupe la voix et vide la file ; la réponse suivante sera lue."""
        self._cancelled = self._epoch
        for q in (self._text_q, self._pcm_q):
            try:
                while True:
                    q.get_nowait()
            except queue.Empty:
                pass
        # Le flux audio se ferme dans le fil du lecteur : PortAudio ne supporte
        # pas une fermeture faite par un autre fil pendant une écriture.
        self._pcm_q.put((self._epoch, 0, _ABORT))

    def speak(self, phrases):
        self._epoch += 1
        ep = self._epoch
        for chunk in group_phrases(phrases):
            self._text_q.put((ep, chunk))
        self._text_q.put((ep, None))

    # -------------------------------------------------------------- synthèse
    def _blocks(self, text):
        cfg = self.cfg
        if self._key and time.monotonic() >= self._azure_after:
            started = False
            try:
                for item in voices.azure_pcm(text, cfg["azure_voice"], cfg["rate"],
                                             self._key, cfg["azure_region"]):
                    started = True
                    yield item
                return
            except Exception as e:  # noqa: BLE001
                log(f"[azure] échec, voix de Windows pendant {AZURE_RETRY} s : {e}")
                self._azure_after = time.monotonic() + AZURE_RETRY
                if started:          # début déjà prononcé : pas de relecture
                    return
        yield from voices.windows_pcm(text, cfg["windows_voice"], cfg["rate"])

    def _synth_loop(self):
        while True:
            ep, text = self._text_q.get()
            if ep <= self._cancelled:
                continue
            if text is None:
                self._pcm_q.put((ep, 0, None))
                continue
            try:
                for hz, pcm in self._blocks(text):
                    if ep <= self._cancelled:
                        break
                    self._pcm_q.put((ep, hz, pcm))
            except Exception as e:  # noqa: BLE001
                log(f"[synthèse] échec : {e}")

    # --------------------------------------------------------------- lecture
    def _play_loop(self):
        try:
            import sounddevice as sd
        except Exception as e:  # noqa: BLE001
            log(f"[audio] sortie audio indisponible : {e}")
            return
        stream, stream_hz = None, 0

        def close(abort):
            nonlocal stream
            if stream is None:
                return
            try:
                if abort:
                    stream.abort()
                else:
                    stream.stop()    # attend la fin du son déjà transmis
                stream.close()
            except Exception as e:  # noqa: BLE001
                log(f"[audio] fermeture : {e}")
            stream = None

        while True:
            ep, hz, pcm = self._pcm_q.get()
            if pcm is _ABORT or ep <= self._cancelled:
                close(abort=True)
                continue
            if pcm is None:
                close(abort=False)
                continue
            try:
                if hz != stream_hz:
                    close(abort=False)   # passage d'Azure à Windows, ou l'inverse
                if stream is None:
                    stream = sd.RawOutputStream(samplerate=hz, channels=1, dtype="int16")
                    stream_hz = hz
                    stream.start()
                    log(f"[audio] son en cours ({hz} Hz)")
                stream.write(pcm)
            except Exception as e:  # noqa: BLE001
                log(f"[audio] lecture : {e}")
                close(abort=True)

    # ----------------------------------------------------------------- Échap
    def _esc_loop(self):
        # Lit l'état de la touche sans l'intercepter : Échap garde son effet
        # dans les autres logiciels, Handy compris.
        user32 = ctypes.WinDLL("user32")
        user32.GetAsyncKeyState.argtypes = [ctypes.c_int]
        user32.GetAsyncKeyState.restype = ctypes.c_ushort
        user32.GetAsyncKeyState(VK_ESCAPE)       # oublie un appui antérieur
        was_down = False
        while True:
            time.sleep(0.02)
            state = user32.GetAsyncKeyState(VK_ESCAPE)
            down = bool(state & 0x8000)
            if (down or state & 1) and not was_down and self.cfg["esc_stops"]:
                self.stop()
            was_down = down

    # --------------------------------------------------- suivi des fichiers
    def _handle_line(self, raw):
        try:
            obj = json.loads(raw)
            if obj.get("type") != "assistant" or not is_recent(obj.get("timestamp")):
                return
            content = obj["message"]["content"]
            text = "\n".join(b["text"] for b in content if b.get("type") == "text")
        except (ValueError, KeyError, TypeError, AttributeError):
            return
        phrases = extract_phrases(text)
        if phrases and self.cfg["enabled"]:
            log(f"[lecture] réponse lue ({len(phrases)} phrases)")
            self.speak(phrases)

    def _read_new(self, path, pos):
        try:
            with open(path, "rb") as fh:
                fh.seek(pos)
                data = fh.read()
        except OSError:
            return pos
        end = data.rfind(b"\n") + 1              # une ligne incomplète attend le tour suivant
        for raw in data[:end].splitlines():
            self._handle_line(raw)
        return pos + end

    def _watch_loop(self):
        # Au lancement, chaque fichier est pris à sa fin : l'historique n'est pas
        # relu. Un fichier apparu ensuite est lu depuis son début, car la première
        # réponse peut déjà s'y trouver.
        positions, first = {}, True
        while True:
            if config.stamp() != self._stamp:
                self.update_config(config.load())
                log(f"[réglages] relus, voix {'Azure' if self._key else 'Windows'}")
                self.on_reload()
            for path in glob.glob(os.path.join(PROJECTS, "**", "*.jsonl"), recursive=True):
                try:
                    size = os.path.getsize(path)
                except OSError:
                    continue
                pos = positions.get(path)
                if pos is None:
                    pos = positions[path] = size if first else 0
                if size < pos:
                    positions[path] = size
                elif size > pos:
                    positions[path] = self._read_new(path, pos)
            first = False
            time.sleep(POLL)
