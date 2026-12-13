# Quad Cortex Tone Studio — Safety & Engineering Rules

- **Never overwrite an occupied preset slot without explicit user confirmation.** Always inspect empty slots via `list_empty_slots` before calling `build_preset` or `save_preset`.
- **Per-scene bypass vs. MUTE (CRITICAL CorOS 4.1+ invariant):** On Quad Cortex blocks, the last readable `param_N` in `param_indices` is **MUTE** (`1.0` cuts the signal dead), NOT bypass. The real bypass parameter is `param_N + 1`. **Always** use `set_block_bypass(row, column, scenes=[...])` for per-scene bypass, and never write `1.0` to `param_N` unless intentionally muting the path.
- **USB-HID exclusivity on Windows:** In `direct` mode, Cortex Control must be closed before calling `connect(mode="direct")`. Always call `disconnect()` after saving presets if the user wants to reopen Cortex Control immediately.
- **PA / XLR Live Sound Defaults:** When targeting PA / FRFR:
  - Set Cab `HPF` between `85–100 Hz` and `LPF` between `7500–8500 Hz` (up to `11000 Hz` for sparkling cleans).
  - Avoid extreme hard Ping-Pong delays (`PING PONG = 0`) so stereo presets collapse cleanly to mono when a venue only patches a single XLR.
  - Enable `TRAILS = 1` on delays and reverbs for seamless scene switching.
  - Tame hall reverbs with `PRE DELAY` (`45–60 ms`), `HIGH PASS` (`250–300 Hz`), and `LOW PASS` (`4500 Hz`) so pick attack stays clear in a live mix.
- **Clean Solo Volume Boost:** Apply solo volume boosts (`+3.5` to `+5.5 dB`) on the **post-cab `OUTPUT VOLUME`** parameter (scene-varying) rather than only pushing pre-amp gain, so compression and saturation do not swallow the volume jump.
- **Full 8-Scene Utilisation:** Default to populating all **8 scenes (A–H)** with clear, descriptive `scene_labels` so the guitarist has every song section and dynamic nuance one footswitch away.
- **Neural DSP X Desktop Plugin Presets:** When generating `.xml` presets for Neural DSP X plugins (e.g., Archetype: John Mayer X, Nolly X, Soldano SLO-100 X), enforce the strict **4–20 character** preset name limit with allowed ASCII characters only.
