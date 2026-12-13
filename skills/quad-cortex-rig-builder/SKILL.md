---
name: quad-cortex-rig-builder
description: Build 8-scene PA-ready Neural DSP Quad Cortex presets over USB-HID, analyse Spotify/YouTube setlists, configure post-cab solo boosts, and optionally generate Neural DSP X (.xml) desktop plugin presets.
---

# Quad Cortex Rig Builder

Build 8-scene PA-ready Neural DSP Quad Cortex presets over USB-HID, analyse Spotify/YouTube setlists, configure post-cab solo boosts, and optionally generate Neural DSP X (.xml) desktop plugin presets.

---

## When to Use

- Building or editing Quad Cortex presets from scratch
- Designing multi-scene cover band banks derived from Spotify or YouTube setlists
- Taming live PA reverbs and cab sims for front-of-house clarity
- Adding clean solo boosts that cut through a full band mix
- Auto-levelling scenes so every song transition feels seamless

---

## Step 1 — Setlist Ingestion (Zero API Keys)

Run the bundled ingestion script to pull track metadata without any external API credentials:

```bash
scripts/spotify_ingest.py <url>
```

The `<url>` argument accepts:

| Source | Example |
|--------|---------|
| Public Spotify playlist | `https://open.spotify.com/playlist/37i9dQZF1DXcBWIGoYBM5M` |
| Single Spotify track | `https://open.spotify.com/track/0VjIjW4GlUZAMYd2vXMi3b` |
| YouTube playlist | `https://www.youtube.com/playlist?list=PL...` |
| YouTube video | `https://www.youtube.com/watch?v=dQw4w9WgXcQ` |

The script extracts all track titles, artists, and (where available) BPM values. It then groups songs into **coherent tonal families** — clusters of tracks that share similar gain structures, modulation depth, or delay character — so each family maps to a single Quad Cortex preset with multiple scenes.

Songs that stand apart (signature riffs, fixed BPMs, unique modulation schemes like pitch-shifted octave fuzz) are promoted to **dedicated presets** rather than being crammed into a shared scene slot.

---

## Step 2 — Connect & Inspect Quad Cortex

### Establish Connection

```
connect(mode="direct")
```

> **Windows note:** Ask the user to close **Cortex Control** first so the USB-HID endpoint is available for exclusive access. If direct mode fails, fall back to:
>
> ```
> connect(mode="bridge")
> ```

### Gather Device Information

Once connected, call these three commands in sequence:

1. **`device_info`** — confirms firmware version (CorOS 4.1+ required for full device hash set) and reports current preset/scene state.
2. **`list_empty_slots`** — identifies available preset slots so the builder knows where to write.
3. **`find_devices`** — resolves exact CorOS 4.1+ device hashes needed for block instantiation. Key devices include:

| Category | Device Hashes |
|----------|--------------|
| Native Amps | `Rols Jazz CH120`, `Brit 2203`, `Freeman 100 Clean`, `Freeman 100 Rhythm`, `Freeman 100 Lead` |
| Native Overdrives | `Dumbbell ODS`, `Victor Squid Ch1`, `Victor Squid Ch2`, `CA John's 2C Ch1`, `CA John's 2C Ch2`, `CA John's 2C Ch3` |
| PCOM Blocks | `Nolly Lead`, `Nolly Overdrive-1`, `John Mayer Smooth Operator`, `John Mayer Halfman OD`, `SLO-100 Chorus` |

Record the resolved hashes — they are passed verbatim to `add_block` calls in subsequent steps.

---

## Step 3 — Signal Chain & Live PA Best Practices

### Standard 2-Row Stereo Grid

| Row | I/O Routing | Purpose |
|-----|-------------|---------|
| **Row 0** | `in_port=1`, `out_port=16` | Gate → Comp → Overdrive → Amps → Cab (core tone path) |
| **Row 2** | `out_port=19` (Multi Out) | Stereo Chorus / Delay / Reverb (time-based effects) |

This layout keeps the dry signal path clean and routes wet effects to a dedicated multi-out bus for FOH processing flexibility.

### Cab PA Cuts

Apply these EQ trims on every cab block to prevent low-mid mud and harsh fizz through large PA systems:

| Parameter | Index | Recommended Range |
|-----------|-------|-------------------|
| **HPF** (High-Pass Filter) | param 16 | `85–100 Hz` |
| **LPF** (Low-Pass Filter) | param 17 | `7500–8500 Hz` (use `11000 Hz` for clean cabs) |

### Mono-Compatible Stereo Delay

Configure the delay block with these settings to maintain mono compatibility on smaller PAs while preserving stereo width on larger systems:

| Parameter | Value |
|-----------|-------|
| `PING PONG` | `0` (off) |
| `HIGH PASS` | `220 Hz` |
| `LOW PASS` | `3500–3800 Hz` |
| `TRAILS` | `1` (on — lets tails ring during scene changes) |
| `DYN DEPTH` | `18–20%` |

**Dual Delay timing** (derived from song BPM):

- **Dotted 1/8 note:** `45000 / bpm` ms
- **Quarter note:** `60000 / bpm` ms

Example: at 120 BPM → dotted 1/8 = 375 ms, quarter = 500 ms.

### Controlled Hall Reverb (`Nordic Concert Hall ST`)

| Parameter | Value |
|-----------|-------|
| `PRE DELAY` | `45–60 ms` (separates reverb attack from dry signal) |
| `HIGH PASS` | `280–300 Hz` |
| `LOW PASS` | `4500 Hz` |
| `TRAILS` | `1` (on) |

These cuts keep the hall reverb from masking vocal frequencies and prevent low-end buildup in live venues.

---

## Step 4 — Full 8-Scene (A–H) Programming & Solo Boosts

### CRITICAL INVARIANT

> **Never use `set_parameter_scenes` on the last readable `param_N` for bypass.**
> That parameter is `MUTE`, and toggling it cuts audio entirely.
>
> Always use:
> ```
> set_block_bypass(row, column, scenes=[8 bools])
> ```
> to control per-scene block on/off states.

### Scene-Level Parameter Automation

Use `set_parameter_scenes` to automate the following parameters across all 8 scenes (A–H):

| Block | Parameters | Notes |
|-------|-----------|-------|
| Amp | `GAIN`, `SAT`, `OUTPUT` | Shape dynamics per song section |
| Delay | `MIX` | Raise for ambient parts, lower for rhythmic tightness |
| Reverb | `MIX` | Increase for pads/atmospheric sections |
| **Cab** | **`OUTPUT VOLUME` (param 18)** | Apply **+3.5 to +5.5 dB** on lead scenes so solos cut through a live PA mix cleanly without touching the amp gain structure |

The cab output boost is the secret weapon for live solo levels — it raises perceived volume post-cab-sim, preserving tone character while adding presence in the mix.

### Scene Labels & Tempo

Label all 8 scenes and set tempo metadata:

```
set_preset_meta(
    tempo=<bpm>,
    scene_labels=["Intro", "Verse", "Chorus", "Bridge", "Solo", "Outro", "Quiet Dyn", "Feedback"],
    default_scene=0
)
```

Adjust labels to match the song structure of each tonal family. The `default_scene` value (0-indexed) determines which scene loads when the preset is first selected on stage.

---

## Step 5 — Save, Verify & Disconnect

1. **Switch to the default scene** so the saved state matches what the user expects on load:
   ```
   switch_scene(default_scene_index)
   ```

2. **Save the preset** to the target empty slot identified in Step 2:
   ```
   save_preset(name="Song Family Name", overwrite=True)
   ```

3. **Disconnect** so the user can reopen Cortex Control without USB-HID conflicts:
   ```
   disconnect()
   ```

After saving, verify by calling `list_empty_slots` again to confirm the slot count decreased and the preset appears in the device's preset list.

---

## Optional Companion Workflow — Neural DSP X Desktop Plugins

When generating companion presets for Neural DSP X desktop plugins (e.g., Quad Cortex plugin, Archetype suites), follow JUCE `ValueTree` binary `.xml` conventions:

- Preset names must be **4–20 character ASCII strings** (no Unicode, no leading/trailing spaces).
- The `.xml` file is a serialised `ValueTree` — parameter IDs map 1:1 with the hardware unit where applicable.
- Scene count and block layout should mirror the Quad Cortex preset for cross-platform consistency.

Use these desktop presets as reference renders or DAW templates when the band rehearses without hardware.
