

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import pyttsx3
import os

# ── Optional: drag-and-drop ──────────────────────
try:
    from tkinterdnd2 import TkinterDnD, DND_FILES
    DND_AVAILABLE = True
except ImportError:
    DND_AVAILABLE = False

# ── Optional: MP3 export ─────────────────────────
try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False

# ── Optional: PDF reading ─────────────────────────
try:
    import PyPDF2
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

# ── Optional: Translation ─────────────────────────
try:
    from deep_translator import GoogleTranslator
    TRANSLATE_AVAILABLE = True
except ImportError:
    TRANSLATE_AVAILABLE = False


# ══════════════════════════════════════════════════
#  LANGUAGES  —  (Display Name, gTTS code, translate code)
# ══════════════════════════════════════════════════
LANGUAGES = [
    ("English (US)",       "en",    "en"),
    ("English (UK)",       "en-uk", "en"),
    ("Urdu",               "ur",    "ur"),
    ("Hindi",              "hi",    "hi"),
    ("Arabic",             "ar",    "ar"),
    ("French",             "fr",    "fr"),
    ("German",             "de",    "de"),
    ("Spanish",            "es",    "es"),
    ("Italian",            "it",    "it"),
    ("Portuguese",         "pt",    "pt"),
    ("Russian",            "ru",    "ru"),
    ("Chinese (Mandarin)", "zh-CN", "zh-CN"),
    ("Japanese",           "ja",    "ja"),
    ("Korean",             "ko",    "ko"),
    ("Turkish",            "tr",    "tr"),
    ("Dutch",              "nl",    "nl"),
    ("Polish",             "pl",    "pl"),
    ("Bengali",            "bn",    "bn"),
    ("Punjabi",            "pa",    "pa"),
    ("Tamil",              "ta",    "ta"),
]


# ══════════════════════════════════════════════════
#  SPEECH ENGINE
# ══════════════════════════════════════════════════
class SpeechEngine:
    def __init__(self, on_word=None, on_done=None):
        self.on_word    = on_word
        self.on_done    = on_done
        self._stop_flag = threading.Event()
        self._engine    = None

    def speak(self, text, rate=175, volume=1.0, voice_id=None):
        self._stop_flag.clear()
        threading.Thread(
            target=self._run,
            args=(text, rate, volume, voice_id),
            daemon=True
        ).start()

    def stop(self):
        self._stop_flag.set()
        if self._engine:
            try:
                self._engine.stop()
            except Exception:
                pass

    def _run(self, text, rate, volume, voice_id):
        try:
            engine = pyttsx3.init()
            self._engine = engine
            engine.setProperty("rate",   rate)
            engine.setProperty("volume", volume)
            if voice_id:
                engine.setProperty("voice", voice_id)
            if self.on_word:
                def _w(name, location, length):
                    if not self._stop_flag.is_set():
                        self.on_word(location, length)
                engine.connect("started-word", _w)
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            print(f"[SpeechEngine] {e}")
        finally:
            self._engine = None
            if self.on_done and not self._stop_flag.is_set():
                self.on_done()

    def get_voices(self):
        try:
            e = pyttsx3.init()
            v = e.getProperty("voices")
            e.stop()
            return v or []
        except Exception:
            return []


# ══════════════════════════════════════════════════
#  BLACK & GOLD COLOUR PALETTE
# ══════════════════════════════════════════════════
C = {
    "bg":       "#0A0A0A",   # near-black background
    "panel":    "#111111",   # panel surface
    "card":     "#1A1A1A",   # card / text area bg
    "border":   "#B8860B",   # dark gold border
    "accent1":  "#FFD700",   # pure gold  — primary accent
    "accent2":  "#FFA500",   # orange-gold — secondary
    "accent3":  "#F5C518",   # IMDb gold — tertiary
    "green":    "#DAA520",   # goldenrod for START
    "green_fg": "#000000",   # black text on gold button
    "red":      "#CC0000",   # dark red for STOP
    "text":     "#FFFFFF",   # white text
    "sub":      "#AAAAAA",   # muted grey
    "disabled": "#2A2A2A",   # disabled bg
    "dis_fg":   "#555555",   # disabled text
    "highlight_bg": "#FFD700",  # gold word highlight
    "highlight_fg": "#000000",  # black text on highlight
}


def _brighten(hx):
    h = hx.lstrip("#")
    r, g, b = int(h[0:2],16), int(h[2:4],16), int(h[4:6],16)
    return "#{:02x}{:02x}{:02x}".format(
        min(255, int(r * 1.15)),
        min(255, int(g * 1.15)),
        min(255, int(b * 1.15))
    )


def make_btn(parent, text, bg, fg, cmd, font_size=13):
    orig = bg
    btn = tk.Button(
        parent, text=text, bg=bg, fg=fg,
        font=("Segoe UI", font_size, "bold"),
        relief="flat", bd=0, padx=18, pady=9,
        cursor="hand2",
        activebackground=_brighten(bg),
        activeforeground=fg,
        command=cmd,
    )
    btn.bind("<Enter>", lambda e: btn.configure(bg=_brighten(orig)))
    btn.bind("<Leave>", lambda e: btn.configure(bg=orig))
    return btn


# ══════════════════════════════════════════════════
#  TRANSLATION HELPER
#  Splits text into chunks ≤4500 chars (Google limit)
#  and translates each chunk, then joins them.
# ══════════════════════════════════════════════════
def translate_text(text, target_lang_code):
    """
    Translate text to target_lang_code using deep-translator.
    Returns translated string or raises Exception.
    Requires internet connection.
    """
    CHUNK = 4500
    words  = text.split()
    chunks = []
    current = []
    length  = 0

    for word in words:
        wl = len(word) + 1
        if length + wl > CHUNK and current:
            chunks.append(" ".join(current))
            current = [word]
            length  = wl
        else:
            current.append(word)
            length += wl
    if current:
        chunks.append(" ".join(current))

    translated_parts = []
    for chunk in chunks:
        result = GoogleTranslator(source="auto", target=target_lang_code).translate(chunk)
        translated_parts.append(result)

    return " ".join(translated_parts)


# ══════════════════════════════════════════════════
#  MAIN APP
# ══════════════════════════════════════════════════
class BookVoiceApp:

    PLACEHOLDER = "  Paste your text here, or drop / open a .txt or .pdf file…"

    def __init__(self, root):
        self.root = root
        self.root.title("BookVoice  —  Text-to-Speech Studio  v4.0")
        self.root.configure(bg=C["bg"])

        sw = root.winfo_screenwidth()
        sh = root.winfo_screenheight()
        w, h = min(980, sw - 40), min(820, sh - 60)
        root.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")
        root.minsize(760, 580)

        self._is_playing = False
        self.engine      = SpeechEngine(on_word=self._on_word, on_done=self._on_done)
        self.voices      = self.engine.get_voices()

        self._build_ui()
        self._style_ttk()

    # ──────────────────────────────────────────────
    def _build_ui(self):
        root = self.root

        # ════ HEADER ══════════════════════════════
        hdr = tk.Frame(root, bg=C["bg"], height=60)
        hdr.pack(fill="x", padx=24, pady=(14, 0))
        hdr.pack_propagate(False)

        tk.Label(hdr, text="BookVoice",
                 bg=C["bg"], fg=C["accent1"],
                 font=("Segoe UI", 28, "bold")).pack(side="left", pady=4)

        tk.Label(hdr, text="  Text-to-Speech Studio",
                 bg=C["bg"], fg=C["sub"],
                 font=("Segoe UI", 13, "italic")).pack(side="left", pady=(12, 0))

        tk.Label(hdr, text=" v4.0 ",
                 bg=C["accent1"], fg=C["bg"],
                 font=("Segoe UI", 9, "bold"),
                 padx=6, pady=2).pack(side="right", pady=(12, 0))

        # gold divider
        tk.Frame(root, bg=C["accent1"], height=2).pack(fill="x", padx=24, pady=(6, 8))

        # ════ DROP BAR ════════════════════════════
        drop_bar = tk.Frame(root, bg=C["panel"], height=42)
        drop_bar.pack(fill="x", padx=24, pady=(0, 8))
        drop_bar.pack_propagate(False)

        inner = tk.Frame(drop_bar, bg=C["panel"])
        inner.pack(fill="both", expand=True, padx=14)

        tk.Label(inner, text="  Drop .txt / .pdf here  —  or  ",
                 bg=C["panel"], fg=C["sub"],
                 font=("Segoe UI", 12, "bold")).pack(side="left")

        lnk = tk.Label(inner, text="Browse & Open",
                       bg=C["panel"], fg=C["accent1"],
                       font=("Segoe UI", 12, "bold underline"),
                       cursor="hand2")
        lnk.pack(side="left")
        lnk.bind("<Button-1>", lambda e: self._open_file())

        if not DND_AVAILABLE:
            tk.Label(inner, text="   (pip install tkinterdnd2 for drag-drop)",
                     bg=C["panel"], fg=C["sub"],
                     font=("Segoe UI", 9, "italic")).pack(side="left")
        else:
            for w in (inner, drop_bar):
                w.drop_target_register(DND_FILES)
                w.dnd_bind("<<Drop>>", self._on_drop)

        # ════ CONTROLS STRIP ══════════════════════
        ctrl_outer = tk.Frame(root, bg=C["panel"], height=58)
        ctrl_outer.pack(fill="x", padx=24, pady=(0, 6))
        ctrl_outer.pack_propagate(False)

        ctrl = tk.Frame(ctrl_outer, bg=C["panel"])
        ctrl.pack(fill="both", expand=True, padx=14, pady=6)

        self._lbl(ctrl, "VOICE")
        self.voice_var = tk.StringVar()
        vnames = [v.name for v in self.voices] if self.voices else ["Default"]
        self.voice_cb = self._combo(ctrl, self.voice_var, vnames, 20)
        if vnames: self.voice_cb.current(0)
        self.voice_cb.pack(side="left", padx=(3, 18))

        self._lbl(ctrl, "LANGUAGE")
        self.lang_var = tk.StringVar()
        lnames = [n for n, _, __ in LANGUAGES]
        self.lang_cb = self._combo(ctrl, self.lang_var, lnames, 20)
        self.lang_cb.current(0)
        self.lang_cb.pack(side="left", padx=(3, 18))

        self._lbl(ctrl, "SPEED")
        self.rate_var = tk.IntVar(value=175)
        self._slider(ctrl, self.rate_var, 80, 300, length=100).pack(side="left", padx=(3, 18))

        self._lbl(ctrl, "VOL")
        self.vol_var = tk.DoubleVar(value=1.0)
        self._slider(ctrl, self.vol_var, 0.1, 1.0, res=0.05, length=80).pack(side="left")

        # ════ BUTTONS ROW (packed BEFORE text area) ═
        btn_row = tk.Frame(root, bg=C["bg"], height=54)
        btn_row.pack(fill="x", padx=24, pady=(0, 6))
        btn_row.pack_propagate(False)

        self.start_btn = make_btn(
            btn_row, "  ▶  START  ", C["green"], C["green_fg"],
            self._start, font_size=14)
        self.start_btn.pack(side="left", padx=(0, 8))

        self.stop_btn = make_btn(
            btn_row, "  ■  STOP  ", C["disabled"], C["dis_fg"],
            self._stop, font_size=14)
        self.stop_btn.pack(side="left", padx=(0, 20))
        self.stop_btn.configure(state="disabled")

        tk.Frame(btn_row, bg=C["border"], width=2).pack(
            side="left", fill="y", padx=(0, 20))

        make_btn(btn_row, "  🌐 Translate & Read  ", C["accent2"], "#000000",
                 self._translate_and_read, font_size=12).pack(side="left", padx=(0, 8))

        make_btn(btn_row, "  💾 Save MP3  ", C["accent1"], "#000000",
                 self._save_mp3, font_size=12).pack(side="left", padx=(0, 8))

        make_btn(btn_row, "  📂 Open File  ", C["card"], C["accent1"],
                 self._open_file, font_size=12).pack(side="left", padx=(0, 8))

        make_btn(btn_row, "  🗑 Clear  ", C["card"], C["sub"],
                 self._clear, font_size=12).pack(side="left")

        # ════ WORD COUNT ══════════════════════════
        cnt_row = tk.Frame(root, bg=C["bg"], height=22)
        cnt_row.pack(fill="x", padx=24)
        cnt_row.pack_propagate(False)
        self.count_var = tk.StringVar(value="")
        tk.Label(cnt_row, textvariable=self.count_var,
                 bg=C["bg"], fg=C["sub"],
                 font=("Segoe UI", 10, "bold italic")).pack(side="left")

        # ════ TEXT AREA (expands) ══════════════════
        border_frame = tk.Frame(root, bg=C["border"])
        border_frame.pack(fill="both", expand=True, padx=24, pady=(4, 6))

        card_frame = tk.Frame(border_frame, bg=C["card"])
        card_frame.pack(fill="both", expand=True, padx=2, pady=2)

        self.text_area = tk.Text(
            card_frame,
            bg=C["card"], fg=C["text"],
            insertbackground=C["accent1"],
            selectbackground=C["accent1"],
            selectforeground="#000000",
            font=("Segoe UI", 14, "bold"),
            wrap="word", relief="flat",
            padx=18, pady=14,
            spacing1=4, spacing3=4,
        )
        self.text_area.pack(side="left", fill="both", expand=True)
        self.text_area.insert("1.0", self.PLACEHOLDER)
        self.text_area.configure(fg=C["sub"])
        self.text_area.tag_configure(
            "highlight",
            background=C["highlight_bg"],
            foreground=C["highlight_fg"])
        self.text_area.bind("<FocusIn>",    self._clear_ph)
        self.text_area.bind("<FocusOut>",   self._restore_ph)
        self.text_area.bind("<KeyRelease>", self._update_counts)

        sb = tk.Scrollbar(card_frame, command=self.text_area.yview,
                          bg=C["panel"], troughcolor=C["bg"], width=10)
        sb.pack(side="right", fill="y")
        self.text_area.configure(yscrollcommand=sb.set)

        # ════ STATUS BAR ══════════════════════════
        self.status_var = tk.StringVar(value="  Ready  —  paste text or open a file.")
        tk.Label(root, textvariable=self.status_var,
                 bg=C["panel"], fg=C["accent1"],
                 font=("Segoe UI", 11, "bold"),
                 anchor="w", padx=14, pady=6
                 ).pack(fill="x", side="bottom")

    # ── Widget helpers ────────────────────────────
    def _lbl(self, p, t):
        tk.Label(p, text=t, bg=C["panel"], fg=C["accent1"],
                 font=("Segoe UI", 8, "bold")).pack(side="left")

    def _combo(self, p, var, values, w):
        return ttk.Combobox(p, textvariable=var, values=values,
                            state="readonly", width=w,
                            font=("Segoe UI", 10))

    def _slider(self, p, var, from_, to, res=1, length=100):
        return tk.Scale(p, variable=var, from_=from_, to=to,
                        resolution=res, orient="horizontal",
                        bg=C["panel"], fg=C["accent1"],
                        troughcolor=C["border"],
                        activebackground=C["accent1"],
                        highlightthickness=0, relief="flat",
                        length=length, showvalue=True,
                        font=("Segoe UI", 8))

    def _style_ttk(self):
        s = ttk.Style()
        s.theme_use("clam")
        s.configure("TCombobox",
                    fieldbackground=C["card"],
                    background=C["card"],
                    foreground=C["text"],
                    selectbackground=C["accent1"],
                    selectforeground="#000000",
                    bordercolor=C["border"],
                    borderwidth=1)
        s.map("TCombobox",
              fieldbackground=[("readonly", C["card"])],
              foreground=[("readonly", C["text"])])

    # ── Placeholder ───────────────────────────────
    def _clear_ph(self, e=None):
        if self.text_area.get("1.0", "end-1c") == self.PLACEHOLDER:
            self.text_area.delete("1.0", "end")
            self.text_area.configure(fg=C["text"])

    def _restore_ph(self, e=None):
        if not self.text_area.get("1.0", "end-1c").strip():
            self.text_area.configure(fg=C["sub"])
            self.text_area.insert("1.0", self.PLACEHOLDER)

    def _update_counts(self, e=None):
        txt = self._get_text()
        if txt:
            self.count_var.set(
                f"  {len(txt.split()):,} words  ·  {len(txt):,} chars")
        else:
            self.count_var.set("")

    # ── File loading ──────────────────────────────
    def _open_file(self):
        path = filedialog.askopenfilename(
            filetypes=[("Text & PDF files", "*.txt *.pdf"),
                       ("Text files",       "*.txt"),
                       ("PDF files",        "*.pdf"),
                       ("All files",        "*.*")])
        if path:
            self._load_file(path)

    def _on_drop(self, event):
        self._load_file(event.data.strip().strip("{}"))

    def _load_file(self, path):
        ext = os.path.splitext(path)[1].lower()
        try:
            if ext == ".pdf":
                content = self._read_pdf(path)
            else:
                with open(path, "r", encoding="utf-8", errors="replace") as f:
                    content = f.read()

            if not content or not content.strip():
                messagebox.showwarning("Empty file",
                    "The file appears to be empty or could not be read.")
                return

            self.text_area.delete("1.0", "end")
            self.text_area.configure(fg=C["text"])
            self.text_area.insert("1.0", content)
            wc = len(content.split())
            self._set_status(
                f"  ✅  Loaded: {os.path.basename(path)}  ({wc:,} words)")
            self._update_counts()

        except Exception as e:
            messagebox.showerror("Error", f"Could not open file:\n{e}")

    def _read_pdf(self, path):
        if not PDF_AVAILABLE:
            messagebox.showerror(
                "PyPDF2 not installed",
                "Run:\n\n    pip install PyPDF2\n\nThen restart.")
            return ""

        pages_text = []
        with open(path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            total  = len(reader.pages)
            self._set_status(f"  ⏳  Reading PDF — {total} pages…")
            self.root.update()
            for page in reader.pages:
                try:
                    t = page.extract_text()
                    if t:
                        pages_text.append(t)
                except Exception:
                    pass
        return "\n\n".join(pages_text)

    def _get_text(self):
        raw = self.text_area.get("1.0", "end-1c")
        if raw.strip() == self.PLACEHOLDER.strip():
            return ""
        return raw.strip()

    # ── Playback ──────────────────────────────────
    def _start(self):
        text = self._get_text()
        if not text:
            messagebox.showwarning("No text",
                "Please paste or open a text / PDF to read.")
            return

        self._is_playing = True
        self.start_btn.configure(state="disabled",
                                 bg=C["disabled"],
                                 activebackground=C["disabled"])
        self.stop_btn.configure(state="normal",
                                bg=C["red"],
                                activebackground=_brighten(C["red"]))
        self._set_status("  🔊  Reading aloud…")

        voice_id = None
        if self.voices:
            idx = self.voice_cb.current()
            if 0 <= idx < len(self.voices):
                voice_id = self.voices[idx].id

        self.engine.speak(text,
                          rate=self.rate_var.get(),
                          volume=self.vol_var.get(),
                          voice_id=voice_id)

    def _stop(self):
        self.engine.stop()
        self._reset_btns()
        self.text_area.tag_remove("highlight", "1.0", "end")
        self._set_status("  ⏹  Stopped.")

    def _reset_btns(self):
        self._is_playing = False
        self.start_btn.configure(state="normal",
                                 bg=C["green"],
                                 activebackground=_brighten(C["green"]))
        self.stop_btn.configure(state="disabled",
                                bg=C["disabled"],
                                activebackground=C["disabled"])

    def _on_word(self, char_index, length):
        def upd():
            self.text_area.tag_remove("highlight", "1.0", "end")
            s = f"1.0 + {char_index} chars"
            e = f"1.0 + {char_index + length} chars"
            self.text_area.tag_add("highlight", s, e)
            self.text_area.see(s)
        self.root.after(0, upd)

    def _on_done(self):
        def upd():
            self._reset_btns()
            self.text_area.tag_remove("highlight", "1.0", "end")
            self._set_status("  ✅  Finished reading!")
        self.root.after(0, upd)

    def _clear(self):
        self._stop()
        self.text_area.delete("1.0", "end")
        self.text_area.configure(fg=C["sub"])
        self.text_area.insert("1.0", self.PLACEHOLDER)
        self.count_var.set("")
        self._set_status("  Cleared.")

    # ── Translate & Read ──────────────────────────
    def _translate_and_read(self):
        """
        Translates the text in the box to the selected language,
        replaces the text area content with the translation,
        then reads it aloud — AND saves it as MP3 if user wants.

        Requires internet. Uses deep-translator (Google Translate).
        Install: pip install deep-translator
        """
        text = self._get_text()
        if not text:
            messagebox.showwarning("No text",
                "Please paste or open a text first.")
            return

        sel  = self.lang_var.get()
        row  = next((r for r in LANGUAGES if r[0] == sel), None)
        if not row:
            return
        name, gtts_code, trans_code = row

        # Skip translation if already English
        if trans_code == "en":
            messagebox.showinfo(
                "Already English",
                "The language is set to English — no translation needed.\n"
                "Press START to read the text aloud.")
            return

        if not TRANSLATE_AVAILABLE:
            messagebox.showerror(
                "deep-translator not installed",
                "To use translation, run:\n\n"
                "    pip install deep-translator\n\n"
                "Then restart the app.\n\n"
                "Note: Translation requires an internet connection.")
            return

        # Ask user what to do after translating
        choice = messagebox.askyesnocancel(
            "Translate",
            f"Translate text to  {name}?\n\n"
            f"• YES  →  Translate and read aloud\n"
            f"• NO   →  Translate only (replace text in box)\n"
            f"• CANCEL  →  Abort",
            icon="question"
        )
        if choice is None:
            return   # cancelled

        self._set_status(f"  🌐  Translating to {name}…  (internet required)")
        self.root.update()

        def do_translate():
            try:
                translated = translate_text(text, trans_code)

                # Update text area with translated text
                def update_ui():
                    self.text_area.delete("1.0", "end")
                    self.text_area.configure(fg=C["text"])
                    self.text_area.insert("1.0", translated)
                    self._update_counts()
                    self._set_status(
                        f"  ✅  Translated to {name}  ({len(translated.split()):,} words)")
                    if choice:   # YES — also read aloud
                        self._start()

                self.root.after(0, update_ui)

            except Exception as ex:
                err = str(ex)
                self.root.after(0, lambda: messagebox.showerror(
                    "Translation failed",
                    f"Could not translate text.\n\n"
                    f"Error: {err}\n\n"
                    f"Make sure you are connected to the internet\n"
                    f"and deep-translator is installed:\n"
                    f"    pip install deep-translator"))
                self.root.after(0, lambda: self._set_status(
                    "  ❌  Translation failed."))

        threading.Thread(target=do_translate, daemon=True).start()

    # ── Save MP3 ──────────────────────────────────
    def _save_mp3(self):
        text = self._get_text()
        if not text:
            messagebox.showwarning("No text",
                "Please paste or open a text first.")
            return

        if not GTTS_AVAILABLE:
            messagebox.showerror(
                "gTTS not installed",
                "Run:\n\n    pip install gTTS\n\nThen restart.")
            return

        sel      = self.lang_var.get()
        row      = next((r for r in LANGUAGES if r[0] == sel), None)
        gtts_code = row[1] if row else "en"

        out = filedialog.asksaveasfilename(
            defaultextension=".mp3",
            filetypes=[("MP3 audio", "*.mp3")],
            title="Save audio as MP3",
            initialfile=f"bookvoice_{gtts_code}.mp3")
        if not out:
            return

        self._set_status(
            f"  ⏳  Saving MP3 in {sel}…  (internet required for gTTS)")
        self.root.update()

        def do_save():
            try:
                tts = gTTS(text=text, lang=gtts_code, slow=False)
                tts.save(out)
                mb = os.path.getsize(out) / (1024 * 1024)
                self.root.after(0, lambda: self._set_status(
                    f"  ✅  Saved: {os.path.basename(out)}  ({mb:.2f} MB)  |  {sel}"))
                self.root.after(0, lambda: messagebox.showinfo(
                    "MP3 Saved!",
                    f"Saved successfully!\n\n"
                    f"File:      {out}\n"
                    f"Size:      {mb:.2f} MB\n"
                    f"Language:  {sel}"))
            except Exception as ex:
                self.root.after(0, lambda: messagebox.showerror(
                    "Save failed", str(ex)))
                self.root.after(0, lambda: self._set_status(
                    "  ❌  MP3 save failed."))

        threading.Thread(target=do_save, daemon=True).start()

    def _set_status(self, msg):
        self.status_var.set(msg)



def main():
    root = TkinterDnD.Tk() if DND_AVAILABLE else tk.Tk()
    BookVoiceApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()