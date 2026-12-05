"""Optional Tk interface for the Kaliki command prompt."""
import os
import re
import shutil
import subprocess
import sys
import time
import tkinter as tk

BACKGROUND = "#242424"
PANEL = "#0b151e"
CYAN = "#60dfef"
TEXT = "#eef3f6"
MUTED = "#bcc7cb"


def connect_display():
    """Use the current display, or find/start a local Termux:X11 session."""
    server = shutil.which("termux-x11")
    display = os.environ.get("DISPLAY", "")
    if not server or (display and not re.fullmatch(r":[0-9]+(?:[.][0-9]+)?", display)):
        return tk.Tk()

    screens = (display,) if display else (":1", ":0")
    for screen in screens:
        try:
            return tk.Tk(screenName=screen)
        except tk.TclError:
            pass

    target = screens[0]
    server_display = target.split(".", 1)[0]
    subprocess.Popen([server, server_display], stdin=subprocess.DEVNULL,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     start_new_session=True)
    deadline = time.monotonic() + 6
    while True:
        try:
            return tk.Tk(screenName=target)
        except tk.TclError:
            if time.monotonic() >= deadline:
                raise
            time.sleep(0.25)


class Hud:
    def __init__(self, root, respond):
        self.root = root
        self.respond = respond
        root.title("PC HUD // MODULAR CORE")
        root.configure(bg=BACKGROUND)
        width = min(660, root.winfo_screenwidth())
        height = min(485, root.winfo_screenheight())
        root.geometry(f"{width}x{height}")
        root.columnconfigure(0, weight=1)
        root.rowconfigure(2, weight=1)

        tk.Label(root, text="PC // Kaliki", font=("monospace", 18, "bold"),
                 bg=BACKGROUND, fg=CYAN).grid(row=0, sticky="w", padx=12, pady=(10, 0))
        tk.Label(root, text="Bereit für deine Eingabe", bg=BACKGROUND,
                 fg=MUTED).grid(row=1, sticky="w", padx=12, pady=(0, 6))

        panel = tk.Frame(root, bg=PANEL)
        panel.grid(row=2, sticky="nsew", padx=12)
        self.log = tk.Text(panel, width=1, height=2, wrap="word", bg=PANEL,
                           fg=TEXT, font="TkFixedFont", relief="flat",
                           padx=8, pady=8, state="disabled")
        scroll = tk.Scrollbar(panel, command=self.log.yview)
        self.log.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.log.pack(side="left", expand=True, fill="both")
        self.log.tag_configure("prompt", foreground=CYAN)

        shortcuts = tk.Frame(root, bg=BACKGROUND)
        shortcuts.grid(row=3, sticky="ew", padx=10, pady=6)
        for column, (label, command) in enumerate(
                (("Status", "status"), ("Datum", "date"), ("System", "system"))):
            shortcuts.columnconfigure(column, weight=1, uniform="shortcut")
            self.button(shortcuts, label, lambda cmd=command: self.submit(cmd)).grid(
                row=0, column=column, sticky="ew", padx=2)

        bar = tk.Frame(root, bg=BACKGROUND)
        bar.grid(row=4, sticky="ew", padx=12, pady=(0, 10))
        bar.columnconfigure(0, weight=1)
        self.entry = tk.Entry(bar, bg=PANEL, fg=TEXT, insertbackground=CYAN,
                              width=1, font="TkFixedFont")
        self.entry.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        self.send = self.button(bar, "Senden", self.submit)
        self.send.grid(row=0, column=1)
        self.entry.bind("<Return>", lambda event: self.submit())
        self.entry.focus_set()
        self.append(">>> PC", "Tippe auf Status oder gib help ein.")

    @staticmethod
    def button(parent, label, action):
        return tk.Button(parent, text=label, command=action, bg="#313c45",
                         fg=TEXT, activebackground=CYAN, activeforeground=PANEL,
                         relief="flat", padx=8, pady=6)

    def append(self, prompt, message):
        self.log.configure(state="normal")
        self.log.insert("end", prompt + "\n", "prompt")
        self.log.insert("end", message + "\n\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def submit(self, command=None):
        if command is None:
            command = self.entry.get().strip()
            self.entry.delete(0, "end")
        if not command:
            return
        if command.lower() == "exit":
            self.root.destroy()
            return
        answer = ("Das Fenster ist bereits geöffnet." if command.lower() == "gui"
                  else self.respond(command))
        self.append(">>> " + command, answer)


def run(respond):
    try:
        root = connect_display()
    except (OSError, tk.TclError) as exc:
        print(f"Kaliki: Kein Grafikfenster geöffnet ({exc}).", file=sys.stderr)
        print("In Termux: Prüfe Termux:X11 und den Wert von DISPLAY.", file=sys.stderr)
        return 1
    Hud(root, respond)
    root.mainloop()
    return 0
