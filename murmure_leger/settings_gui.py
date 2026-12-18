"""Fenêtre Réglages (tkinter), lancée dans un programme séparé."""

import threading
import tkinter as tk
import winsound
from tkinter import messagebox, ttk

from . import config, voices

SAMPLE = "Bonjour, voici un essai de la voix choisie."


def build(root):
    cfg = config.load()
    root.title("Murmure léger - Réglages")
    root.resizable(False, False)
    frm = ttk.Frame(root, padding=16)
    frm.grid()
    row = 0

    def add(text, widget, button=None):
        nonlocal row
        ttk.Label(frm, text=text).grid(row=row, column=0, sticky="w", padx=(0, 12), pady=4)
        widget.grid(row=row, column=1, sticky="we", pady=4)
        if button:
            button.grid(row=row, column=2, padx=(8, 0))
        row += 1

    def wide(widget, sticky="w"):
        nonlocal row
        widget.grid(row=row, column=0, columnspan=3, sticky=sticky, pady=4)
        row += 1

    try:
        installed = voices.windows_voices()
    except Exception as e:  # noqa: BLE001
        config.log(f"[réglages] voix de Windows : {e}")
        installed = []
    win_v = tk.StringVar(value=cfg["windows_voice"])
    az_v = tk.StringVar(value=cfg["azure_voice"])
    region = tk.StringVar(value=cfg["azure_region"])
    rate = tk.StringVar(value=str(cfg["rate"]))
    key = tk.StringVar()
    esc = tk.BooleanVar(value=cfg["esc_stops"])
    status = tk.StringVar()
    forget = {"key": False}          # effacement demandé, appliqué à l'enregistrement

    def key_state():
        if forget["key"]:
            status.set("La clé Azure sera effacée à l'enregistrement.")
        elif config.get_azure_key():
            status.set("Clé Azure enregistrée : la voix Azure est utilisée.")
        else:
            status.set("Pas de clé Azure : la voix de Windows est utilisée.")

    def read_rate():
        try:
            return max(config.RATE_MIN, min(config.RATE_MAX, int(rate.get())))
        except ValueError:
            raise ValueError("La vitesse est un nombre entier, par exemple 20.") from None

    def test(kind):
        try:
            r = read_rate()
            k = key.get().strip() or config.get_azure_key()
            if kind == "azure" and not k:
                raise ValueError("Saisissez d'abord une clé Azure.")
        except ValueError as e:
            messagebox.showwarning("Murmure léger", str(e), parent=root)
            return
        win, azure, reg = win_v.get(), az_v.get().strip(), region.get().strip()

        def work():
            try:
                if kind == "azure":
                    wav = voices.to_wav(voices.azure_pcm(SAMPLE, azure, r, k, reg))
                else:
                    wav = voices.windows_wav(SAMPLE, win, r)
                winsound.PlaySound(wav, winsound.SND_MEMORY)
            except Exception as e:  # noqa: BLE001
                text = f"Essai impossible : {e}"
                root.after(0, lambda: messagebox.showerror("Murmure léger", text, parent=root))
        threading.Thread(target=work, daemon=True).start()

    def forget_key():
        forget["key"] = bool(config.get_azure_key())
        key.set("")
        key_state()

    def save():
        try:
            r = read_rate()
            if key.get().strip():
                config.set_azure_key(key.get().strip())
            elif forget["key"]:
                config.set_azure_key("")
            config.update(
                windows_voice=win_v.get(), esc_stops=esc.get(), rate=r,
                azure_voice=az_v.get().strip() or config.DEFAULTS["azure_voice"],
                azure_region=region.get().strip() or config.DEFAULTS["azure_region"])
        except Exception as e:  # noqa: BLE001
            messagebox.showerror("Murmure léger", f"Enregistrement impossible : {e}", parent=root)
            return
        root.destroy()

    add("Voix de Windows",
        ttk.Combobox(frm, textvariable=win_v, values=installed, state="readonly", width=36),
        ttk.Button(frm, text="Essayer", command=lambda: test("windows")))
    add("Vitesse (%)", ttk.Spinbox(frm, textvariable=rate, increment=5,
                                   from_=config.RATE_MIN, to=config.RATE_MAX))
    wide(ttk.Checkbutton(frm, text="Échap coupe la voix", variable=esc))
    wide(ttk.Separator(frm), sticky="we")
    wide(ttk.Label(frm, textvariable=status))
    add("Clé Azure (facultative)", ttk.Entry(frm, textvariable=key, show="*"),
        ttk.Button(frm, text="Effacer", command=forget_key))
    add("Région Azure", ttk.Entry(frm, textvariable=region))
    add("Voix Azure", ttk.Combobox(frm, textvariable=az_v, values=voices.AZURE_VOICES),
        ttk.Button(frm, text="Essayer", command=lambda: test("azure")))
    buttons = ttk.Frame(frm)
    wide(buttons, sticky="e")
    ttk.Button(buttons, text="Annuler", command=root.destroy).grid(row=0, column=0, padx=8)
    ttk.Button(buttons, text="Enregistrer", command=save).grid(row=0, column=1)
    key_state()


def main():
    root = tk.Tk()
    build(root)
    root.mainloop()
