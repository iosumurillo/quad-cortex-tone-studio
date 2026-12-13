<p align="center">
  <img src="assets/logo.png" width="112" alt="Quad Cortex Tone Studio Logo" />
</p>

# Quad Cortex Tone Studio

**AI-powered 8-scene live PA rig builder for the Neural DSP Quad Cortex — directly over USB-HID.**

Stop clicking through menus. Tell your AI assistant what you need on stage and watch it build, patch, and switch your entire rig in real time.

---

## Features

### 🔌 Direct USB-HID Control
Talks straight to the Quad Cortex via [`lexasoft123/qc-mcp`](https://github.com/lexasoft123/qc-mcp) — no Cortex Control UI scraping, no USBPcap driver headaches. Clean, fast, bidirectional USB-HID protocol with zero middlemen.

### 🎛️ Full 8-Scene (A–H) Preset Architecture
Every scene from A through H is first-class: name it, populate it, reorder blocks, and switch between them seamlessly. **TRAILS ON** spillover ensures reverb and delay tails ring out across scene changes so nothing gets chopped mid-wash.

### 🎵 Spotify & YouTube Ingestion — No API Keys Required
Drop a public playlist or song link and `scripts/spotify_ingest.py` extracts the full track and artist list (without API keys) so the AI can group your setlist into coherent tonal banks and dedicated song presets. Works with both Spotify and YouTube URLs out of the box.

### 🎚️ Live PA / XLR Engineering Defaults
Purpose-built for front-of-house and solo-performer scenarios:

- **Cab HPF/LPF** — tightens low end and tames fizz for PA systems.
- **Mono-compatible stereo Dual Delay** — wide ping-pong in the mix, solid in mono.
- **Pre-Delay + High-Pass Valhalla / Nordic Hall reverbs** — lush ambience that never muddies the vocal pocket.
- **+4 dB post-cab solo boosts** — instant lead lift without re-stomping gain stages.

### 📦 Full CorOS 4.1+ Native Amp & FX Catalog + PCOM Plugin Blocks
Complete access to every amp, cab, and effect in CorOS 4.1+, plus third-party **PCOM plugin blocks**:

- Archetype Nolly X
- Soldano SLO-100 X
- Archetype John Mayer X

### 🛡️ Built-In Safety Rules
The AI won't blow up your board:

- **Never overwrites occupied slots without permission** — asks first, writes second.
- **Strict bypass vs. MUTE protection** — knows the difference and uses the right one every time.

---

## Installation

### From Antigravity CLI / GitHub

```bash
agy plugin install https://github.com/iosumurillo/quad-cortex-tone-studio
```

### Prerequisites

| Requirement | Details |
|---|---|
| **Quad Cortex** | Connected via USB to the host machine |
| **`uv` / `uvx`** | Python package runner — install from [astral.sh](https://astral.sh) or run the bundled helper scripts below |
| **Cortex Control** | Close before Direct-mode writes on Windows (USB-HID exclusive lock) |

#### Install `qc-mcp` Helper Scripts

**Windows (PowerShell):**

```powershell
scripts/install-qc-mcp.ps1
```

**Linux / macOS (Bash):**

```bash
scripts/install-qc-mcp.sh
```

---

## Example Prompts

Try these with your AI assistant once the plugin is loaded:

- *"Build me a clean Fender-style scene on Slot A with Nordic Hall reverb and trails on."*
- *"Set up a high-gain metal rhythm lead pair across Scenes A and B — Nolly X for rhythm, SLO-100 X boost for leads."*
- *"Ingest this Spotify playlist and suggest tone pairings for each song."* → `https://open.spotify.com/playlist/...`
- *"Add a +4 dB solo boost after the cab block on Scene C without touching anything else."*
- *"Switch to Scene D and mute the second delay tap."*
- *"Create a John Mayer-style clean scene with touch-responsive dynamics using Archetype John Mayer X."*

---

## Credits & License

| | |
|---|---|
| **USB-HID MCP Transport** | [`lexasoft123/qc-mcp`](https://github.com/lexasoft123/qc-mcp) — the backbone that makes direct Quad Cortex control possible |
| **Hardware & Firmware** | [Neural DSP](https://neuraldsp.com) for the Quad Cortex and CorOS ecosystem |
| **Plugin Author** | Jos Thornson ([@JosThornson](https://github.com/JosThornson)) |

### License

This project is released under the **MIT License**. See [LICENSE](LICENSE) for full details.

---

*Built with ❤️ for guitarists who'd rather play than click.*
