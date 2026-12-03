# Shipping VoxKey to friends without the virus scare

Your goal: friends download VoxKey and it does **not** look like malware. Here's
the real deal, no sugar-coating.

## Why a homemade app gets flagged (even when it's clean)

An app isn't flagged for *what it does* — it's flagged because it's **unsigned**
and **unknown**. Windows SmartScreen and macOS Gatekeeper warn on any new app
that hasn't built up a reputation yet. This is normal for small software and
happens to legit indie developers constantly. It is **not** proof of a virus.

Two things earn trust: **a signing certificate** and **download history**. Even
with a certificate, the warning can linger until enough people have downloaded
the file. (Microsoft's EV certificates no longer grant instant trust.)

## The three levels of "safe to share"

### Level 1 — Free, do this no matter what
- **Keep it open source on GitHub.** Public code = anyone can verify it's clean.
  This is the single most reassuring thing for a friend.
- **Release from GitHub Releases**, not a random file host. GitHub is trusted and
  scans uploads.
- **Publish a SHA-256 checksum** for each file so friends can confirm the download
  wasn't tampered with.
- **Tell friends to scan it** on [virustotal.com](https://www.virustotal.com) —
  it checks the file against 70+ antivirus engines in seconds.
- **Write clear "first launch" steps** (below) so the warning doesn't scare them.

### Level 2 — ~$100/year, removes most warnings
- **Windows:** an Azure Trusted/Artifact Signing subscription (~$10/month) or an
  OV code-signing certificate (~$150–300/year). Reputation still builds over the
  first bunch of downloads, then warnings fade.
- **macOS:** an **Apple Developer ID** ($99/year) lets you sign **and notarize**
  the app, which removes the Gatekeeper warning entirely.

### Level 3 — Free, zero warnings, but gives up your brand
- Ship through the **Microsoft Store** (and/or Mac App Store). The store re-signs
  your app, so users never see a SmartScreen warning. Trade-off: store review and
  less control over the install experience.

## Packaging the engine into a real app

```bash
pip install pyinstaller

# Windows -> dist/VoxKey.exe
pyinstaller --onefile --name VoxKey --noconsole voxkey.py

# macOS -> dist/VoxKey.app
pyinstaller --windowed --name VoxKey voxkey.py
```

Then:
- **Windows:** sign `VoxKey.exe` with `signtool` using your certificate, wrap it in
  an installer (Inno Setup / NSIS), sign that too, upload to GitHub Releases.
- **macOS:** `codesign` the `.app`, build a `.dmg`, then `notarytool` to notarize
  and `stapler` to staple the ticket. Upload the `.dmg` to GitHub Releases.

## The "first launch" note to give friends

> VoxKey is a new indie app, so the first time you open it your computer may warn
> you it's from an "unknown publisher." That's expected — it isn't a virus.
> **Windows:** click **More info → Run anyway.**
> **Mac:** right-click the app → **Open**, then **Open** again.
> Want to be sure first? Scan the file on virustotal.com or check its SHA-256 on
> the Releases page.

## My honest recommendation

For a handful of friends: **Level 1 is enough** — open source + GitHub Releases +
a checksum + the first-launch note. If VoxKey grows and you're tired of friends
seeing warnings, add the **$99 Apple Developer ID** for Mac first (it fully clears
the Mac warning), and Windows signing when it's worth it.

If you'd rather not maintain an app at all, there are mature open-source tools that
already do exactly this (system-wide push-to-talk Whisper dictation) — I can point
you to a couple you could just send to friends as-is, or fork and rebrand as VoxKey.
