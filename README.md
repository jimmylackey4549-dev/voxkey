<!-- Replace JIMMYLACKEY4549-DEV below with your GitHub username before pushing. -->

# 🎙️ VoxKey

**Hold a key. Say it. It types.**

VoxKey turns any key into a push-to-talk mic. Hold it, speak, and your words land
in whatever text box you're in — game chat, Discord, your browser, a doc. Any app,
anywhere a cursor blinks. Runs **offline** by default, so your audio never leaves
your machine.

🌐 **Website:** _add your VoxKey site link here_
📦 **Download:** [Releases](https://github.com/JIMMYLACKEY4549-DEV/voxkey/releases)
🆓 Free & open source (MIT) — read every line below, nothing hidden.

---

## Download & run

> VoxKey is early and not code-signed yet, so your computer may show an
> "unknown publisher" notice the first time — that's normal for new indie apps,
> **not** a virus. See [SAFE_DISTRIBUTION.md](SAFE_DISTRIBUTION.md).

1. Download the latest `VoxKey-source.zip` from
   [Releases](https://github.com/JIMMYLACKEY4549-DEV/voxkey/releases) and unzip it.
2. **Windows:** double-click **`Start VoxKey (Windows).bat`**
   **Mac:** double-click **`Start VoxKey (Mac).command`**
3. First run installs what it needs and downloads the voice model (a few minutes,
   once). After that it's instant and offline.

You'll need **Python 3.10+** installed — the launcher tells you where to get it if
you don't have it. (A one-click signed installer is on the roadmap; see below.)

### Prefer to do it by hand?

```bash
pip install -r requirements.txt
python voxkey.py
```

---

## Use it

- Click into any text box, **hold your push-to-talk key** (right Alt by default),
  speak, and let go. Your cleaned-up text appears at the cursor.
- Change the key, pick hold-vs-toggle, and choose a model in **`config.yaml`**.

Bind push-to-talk to a keyboard key, a mouse side-button, a foot pedal, a Stream
Deck, or any macro pad — anything that can send a keystroke.

---

## Is it safe? (for friends)

- **It's open source** — the whole engine is [`voxkey.py`](voxkey.py), ~250 lines.
  Read it. Nothing phones home in local mode.
- **Scan it** on [VirusTotal](https://www.virustotal.com) if you like.
- **Match the checksum** on the Releases page.
- The first-launch "unknown publisher" screen is expected — Windows: *More info →
  Run anyway*; Mac: right-click → *Open*.

---

## Honest limitations

- **Anti-cheat games** may block simulated keystrokes while focused — a limit of
  the anti-cheat, not VoxKey. Alt-tab or overlay chat usually still works.
- **Not a finished installer yet.** It's a terminal app today. Roadmap: system
  tray + settings window → packaged `.exe`/`.app` → signed & notarized →
  one-click download. Packaging steps are in
  [SAFE_DISTRIBUTION.md](SAFE_DISTRIBUTION.md).

---

## Tech

Python · [pynput](https://github.com/moses-palmer/pynput) (hotkey + typing) ·
[sounddevice](https://python-sounddevice.readthedocs.io) (mic) ·
[faster-whisper](https://github.com/SYSTRAN/faster-whisper) (on-device speech).
Optional cloud backend via your own OpenAI key.

MIT licensed. PRs welcome.
