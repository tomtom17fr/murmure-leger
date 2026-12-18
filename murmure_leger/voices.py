"""Synthèse vocale : voix de Windows (par défaut) ou voix Azure (si une clé existe).

`windows_pcm` et `azure_pcm` produisent des couples (fréquence, bloc PCM), en
mono 16 bits, par blocs d'environ 100 ms.
"""

import io
import wave
from xml.sax.saxutils import escape, quoteattr

import requests

AZURE_RATE = 24000                   # Hz
AZURE_VOICES = [
    "fr-FR-HenriNeural", "fr-FR-DeniseNeural", "fr-FR-AlainNeural",
    "fr-FR-BrigitteNeural", "fr-FR-CelesteNeural", "fr-FR-ClaudeNeural",
    "fr-FR-CoralieNeural", "fr-FR-EloiseNeural", "fr-FR-JacquelineNeural",
    "fr-FR-JeromeNeural", "fr-FR-JosephineNeural", "fr-FR-MauriceNeural",
    "fr-FR-YvesNeural", "fr-FR-YvetteNeural",
    "fr-FR-VivienneMultilingualNeural", "fr-FR-RemyMultilingualNeural",
]


# ---------------------------------------------------------------- Windows
def windows_voices():
    """Noms des voix installées, les françaises en tête."""
    from winrt.windows.media.speechsynthesis import SpeechSynthesizer
    found = sorted(SpeechSynthesizer.all_voices,
                   key=lambda v: not v.language.lower().startswith("fr"))
    return [v.display_name for v in found]


def _pick_windows_voice(name):
    # Voix demandée, sinon une voix française, sinon la voix par défaut de Windows.
    from winrt.windows.media.speechsynthesis import SpeechSynthesizer
    found = list(SpeechSynthesizer.all_voices)
    for v in found:
        if v.display_name == name:
            return v
    for v in found:
        if v.language.lower().startswith("fr"):
            return v
    return SpeechSynthesizer.default_voice


def windows_wav(text, voice, rate):
    """Texte -> fichier WAV complet (octets)."""
    from winrt.windows.media.speechsynthesis import SpeechSynthesizer
    from winrt.windows.storage.streams import DataReader
    synth = SpeechSynthesizer()
    synth.voice = _pick_windows_voice(voice)
    synth.options.speaking_rate = 1 + rate / 100
    stream = synth.synthesize_text_to_stream_async(text).get()
    size = stream.size
    reader = DataReader(stream.get_input_stream_at(0))
    reader.load_async(size).get()
    data = bytearray(size)
    reader.read_bytes(data)
    return bytes(data)


def windows_pcm(text, voice, rate):
    with wave.open(io.BytesIO(windows_wav(text, voice, rate)), "rb") as w:
        if w.getnchannels() != 1 or w.getsampwidth() != 2:
            raise RuntimeError("format audio de Windows inattendu")
        hz = w.getframerate()
        while block := w.readframes(hz // 10):
            yield hz, block


# ------------------------------------------------------------------ Azure
def azure_pcm(text, voice, rate, key, region):
    """Synthèse en flux : le son part avant la fin du calcul de la phrase."""
    locale = "-".join(voice.split("-")[:2])
    ssml = (
        f"<speak version='1.0' xml:lang={quoteattr(locale)}>"
        f"<voice name={quoteattr(voice)}>"
        f"<prosody rate='{rate:+d}%'>{escape(text)}</prosody>"
        "</voice></speak>"
    )
    with requests.post(
        f"https://{region}.tts.speech.microsoft.com/cognitiveservices/v1",
        headers={
            "Ocp-Apim-Subscription-Key": key,
            "Content-Type": "application/ssml+xml",
            "X-Microsoft-OutputFormat": "raw-24khz-16bit-mono-pcm",
            "User-Agent": "murmure-leger",
        },
        data=ssml.encode("utf-8"), stream=True, timeout=(5, 30),
    ) as r:
        r.raise_for_status()
        rest = b""
        for block in r.iter_content(chunk_size=AZURE_RATE // 10 * 2):
            block = rest + block
            n = len(block) - len(block) % 2      # échantillons entiers de 2 octets
            rest = block[n:]
            if n:
                yield AZURE_RATE, block[:n]


def to_wav(blocks):
    """Assemble des blocs (fréquence, PCM) en un fichier WAV (octets)."""
    blocks = list(blocks)
    out = io.BytesIO()
    with wave.open(out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(blocks[0][0] if blocks else AZURE_RATE)
        w.writeframes(b"".join(b for _, b in blocks))
    return out.getvalue()
