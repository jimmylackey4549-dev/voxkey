#!/usr/bin/env python3
"""
VoxKey — hold a key, speak, and it types into whatever text box is focused.

A small, honest push-to-talk dictation engine for Windows & macOS.
- Hold your push-to-talk key  -> records your current mic
- Release it                  -> transcribes locally (offline) and types the text
- Works in any app where a cursor blinks (see README for the anti-cheat caveat)

This is the reference engine. It runs from the terminal today; packaging it into
a signed, double-clickable app is covered in SAFE_DISTRIBUTION.md.
"""

import sys
import time
import queue
import threading
import wave
import tempfile
import os

try:
    import yaml
except ImportError:
    sys.exit("Missing dependency: pyyaml.  Run:  pip install -r requirements.txt")

try:
    import numpy as np
    import sounddevice as sd
    from pynput import keyboard
except ImportError as e:
    sys.exit(f"Missing dependency: {e.name}.  Run:  pip install -r requirements.txt")

SAMPLE_RATE = 16000          # Whisper models expect 16 kHz mono
CHANNELS = 1
HERE = os.path.dirname(os.path.abspath(__file__))


# --------------------------------------------------------------------------- #
# Config
# --------------------------------------------------------------------------- #
DEFAULTS = {
    "hotkey": "alt_r",        # the push-to-talk key (see README for names)
    "mode": "hold",           # "hold" = push-to-talk, "toggle" = press once on/off
    "backend": "local",       # "local" (offline) or "openai" (cloud, needs api_key)
    "model": "base.en",       # local model: tiny.en / base.en / small.en / medium / large-v3
    "language": "en",
    "min_seconds": 0.3,       # ignore accidental taps shorter than this
    "openai_api_key": "",     # only used if backend == "openai"
    "type_delay": 0.004,      # seconds between characters when typing out text
}


def load_config():
    path = os.path.join(HERE, "config.yaml")
    cfg = dict(DEFAULTS)
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            user = yaml.safe_load(f) or {}
        cfg.update({k: v for k, v in user.items() if v is not None})
    return cfg


# --------------------------------------------------------------------------- #
# Hotkey matching
# --------------------------------------------------------------------------- #
def build_matcher(hotkey: str):
    """
    Return a predicate match(key) -> bool for the configured push-to-talk key.

    Accepts either a named special key (alt, alt_r, ctrl, shift, cmd, f8, space,
    caps_lock, ...) or a single character ("v", "`", etc.).
    """
    name = hotkey.strip().lower()

    # Modifier keys arrive in left/right (and AltGr) variants. Group them so a
    # config value like "alt_r" also matches what Windows really reports for the
    # right Alt key, which is often "alt_gr".
    families = {
        "alt":     {"alt", "alt_l", "alt_r", "alt_gr"},
        "alt_l":   {"alt_l"},
        "alt_r":   {"alt_r", "alt_gr"},
        "ctrl":    {"ctrl", "ctrl_l", "ctrl_r"},
        "ctrl_l":  {"ctrl_l"},
        "ctrl_r":  {"ctrl_r"},
        "shift":   {"shift", "shift_l", "shift_r"},
        "shift_l": {"shift_l"},
        "shift_r": {"shift_r"},
        "cmd":     {"cmd", "cmd_l", "cmd_r"},
    }

    if name in families:
        valid = families[name]

        def match(key):
            return isinstance(key, keyboard.Key) and key.name in valid
        return match

    special = getattr(keyboard.Key, name, None)
    if special is not None:
        def match(key):
            return isinstance(key, keyboard.Key) and key == special
        return match

    target = keyboard.KeyCode.from_char(name)

    def match(key):
        return isinstance(key, keyboard.KeyCode) and key.char == target.char
    return match


# --------------------------------------------------------------------------- #
# Transcription backends
# --------------------------------------------------------------------------- #
class LocalWhisper:
    """Offline transcription with faster-whisper (CTranslate2). Audio never leaves the machine."""

    def __init__(self, cfg):
        try:
            from faster_whisper import WhisperModel
        except ImportError:
            sys.exit("Local backend needs faster-whisper.  Run:  pip install faster-whisper")
        # Runs on the CPU by default so it works on any machine (no CUDA needed).
        # If you have an NVIDIA GPU *and* its CUDA libraries installed, you can
        # change device to "cuda" for more speed.
        print(f"[VoxKey] loading local model '{cfg['model']}' (first run downloads it)...")
        self.model = WhisperModel(cfg["model"], device="cpu", compute_type="int8")
        self.language = cfg["language"]

    def transcribe(self, audio: np.ndarray) -> str:
        segments, _ = self.model.transcribe(
            audio, language=self.language, vad_filter=True, beam_size=5
        )
        return " ".join(s.text.strip() for s in segments).strip()


class OpenAIWhisper:
    """Optional cloud backend. Opt-in only; sends audio to OpenAI with your own key."""

    def __init__(self, cfg):
        if not cfg.get("openai_api_key"):
            sys.exit("backend 'openai' needs openai_api_key in config.yaml")
        try:
            from openai import OpenAI
        except ImportError:
            sys.exit("Cloud backend needs the openai package.  Run:  pip install openai")
        self.client = OpenAI(api_key=cfg["openai_api_key"])
        self.language = cfg["language"]

    def transcribe(self, audio: np.ndarray) -> str:
        path = _write_wav(audio)
        try:
            with open(path, "rb") as f:
                r = self.client.audio.transcriptions.create(
                    model="whisper-1", file=f, language=self.language
                )
            return r.text.strip()
        finally:
            os.remove(path)


def _write_wav(audio: np.ndarray) -> str:
    fd, path = tempfile.mkstemp(suffix=".wav")
    os.close(fd)
    pcm = np.clip(audio, -1, 1)
    pcm = (pcm * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(CHANNELS)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(pcm.tobytes())
    return path


# --------------------------------------------------------------------------- #
# The engine
# --------------------------------------------------------------------------- #
class VoxKey:
    def __init__(self, cfg):
        self.cfg = cfg
        self.match = build_matcher(cfg["hotkey"])
        self.mode = cfg["mode"]
        self.min_seconds = float(cfg["min_seconds"])
        self.type_delay = float(cfg["type_delay"])

        self.backend = LocalWhisper(cfg) if cfg["backend"] == "local" else OpenAIWhisper(cfg)
        self.kbd = keyboard.Controller()

        self._frames = queue.Queue()
        self._stream = None
        self._recording = False
        self._started_at = 0.0

    # --- audio ---------------------------------------------------------------
    def _audio_cb(self, indata, frames, t, status):
        if self._recording:
            self._frames.put(indata.copy())

    def _start(self):
        if self._recording:
            return
        self._recording = True
        self._started_at = time.time()
        while not self._frames.empty():
            self._frames.get_nowait()
        self._stream = sd.InputStream(
            samplerate=SAMPLE_RATE, channels=CHANNELS, dtype="float32",
            callback=self._audio_cb,
        )
        self._stream.start()
        print("[VoxKey] listening...")

    def _stop_and_type(self):
        if not self._recording:
            return
        self._recording = False
        dur = time.time() - self._started_at
        if self._stream:
            self._stream.stop()
            self._stream.close()
            self._stream = None

        chunks = []
        while not self._frames.empty():
            chunks.append(self._frames.get_nowait())
        if dur < self.min_seconds or not chunks:
            print("[VoxKey] (too short, ignored)")
            return

        audio = np.concatenate(chunks, axis=0).flatten()
        # transcribe off the listener thread so the keyboard stays responsive
        threading.Thread(target=self._do_transcribe, args=(audio,), daemon=True).start()

    def _do_transcribe(self, audio):
        t0 = time.time()
        try:
            text = self.backend.transcribe(audio)
        except Exception as e:
            print(f"[VoxKey] transcription failed: {e}")
            return
        if not text:
            print("[VoxKey] (nothing recognized)")
            return
        print(f"[VoxKey] +{int((time.time()-t0)*1000)}ms  ->  {text!r}")
        self._type(text)

    def _type(self, text):
        # Types into whatever window/field currently has focus.
        for ch in text:
            try:
                self.kbd.type(ch)
            except Exception:
                pass
            if self.type_delay:
                time.sleep(self.type_delay)

    # --- key handling --------------------------------------------------------
    def on_press(self, key):
        if not self.match(key):
            return
        if self.mode == "hold":
            self._start()
        else:  # toggle
            if self._recording:
                self._stop_and_type()
            else:
                self._start()

    def on_release(self, key):
        if self.mode == "hold" and self.match(key):
            self._stop_and_type()

    def run(self):
        print("=" * 56)
        print(f"  VoxKey ready.  Push-to-talk key: {self.cfg['hotkey']}  "
              f"({self.mode})")
        print(f"  Backend: {self.cfg['backend']}   Model: {self.cfg['model']}")
        print("  Click into any text box, hold your key, and speak.")
        print("  Ctrl+C here to quit.")
        print("=" * 56)
        with keyboard.Listener(on_press=self.on_press, on_release=self.on_release) as L:
            L.join()


def main():
    cfg = load_config()
    try:
        VoxKey(cfg).run()
    except KeyboardInterrupt:
        print("\n[VoxKey] bye.")


if __name__ == "__main__":
    main()
