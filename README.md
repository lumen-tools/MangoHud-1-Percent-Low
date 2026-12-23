# MangoHud 1% Low

A [Decky Loader](https://github.com/SteamDeckHomebrew/decky-loader) plugin for SteamOS that adds the **1% low** frame rate to Steam's performance overlay, levels 2, 3 and 4.

One switch: **Show 1% low**, on or off. And a button to start the 1% low over: **Reset 1% low**.

<p align="center">
  <img src="docs/images/screenshot.png" width="320" alt="MangoHud 1% Low in the Quick Access Menu">
  <br>
  <sub>The plugin's own interface, rendered outside of Steam with example values.</sub>
</p>

## Why 1% low?

The 1% low is the frame rate of the slowest 1% of frames. It shows how low the frame rate drops, not only how high it is on average. To choose a frame-rate limit, set the limit at or just below the 1% low you see in a game: then the game can hold that frame rate almost all of the time, and it feels smooth.

The value covers the last 10,000 frames (almost 3 minutes at 60 FPS), so give it a moment after loading or changing settings.

## Reset

To start the 1% low over, for example after a loading screen or before you try a frame-rate limit:

- **Reset 1% low** in the plugin: the menu closes at once, and after 3 seconds the 1% low starts over, so the menu does not count in it. Then the message **1% Low reset** appears. Open the menu again during these 3 seconds, and the button shows the countdown.
- **Right Shift + F9** on a keyboard: MangoHud's own shortcut, works at any time.

## Where it appears

- **Level 2** (horizontal bar): right after the frame rate, labeled `1%`.
- **Levels 3 and 4**: in the line below the frame rate, labeled `1%`.
- Level 1 stays as it is.

To make room for it, while the switch is on:

- **Level 2** leaves out the CPU and GPU power (W), so the bar keeps about its usual width.
- **Level 4** leaves out the app frame-time graph ("App") and "Display Hz".

Turn the switch off and both levels look as before.

## Install

**Type:** Decky plugin, for SteamOS devices only (Steam Deck, Legion Go S, Steam Machine …). It is not in the Decky Plugin Store, and there is no Windows or Mac version.

1. Install [Decky Loader](https://github.com/SteamDeckHomebrew/decky-loader) if you do not have it yet.
2. Open the Quick Access Menu (**…** button) → Decky (plug icon) → **gear icon** → **General** and turn on **Developer mode**.
3. In the same settings, open **Developer** → **Install Plugin from URL** and enter:
   ```
   https://github.com/lumen-tools/MangoHud-1-Percent-Low/releases/latest/download/MangoHud-1-Percent-Low.zip
   ```
   Or download `MangoHud-1-Percent-Low.zip` from the [latest release](https://github.com/lumen-tools/MangoHud-1-Percent-Low/releases/latest) (in desktop mode, do not unzip it) and choose **Install Plugin from ZIP File**.
4. Open the Quick Access Menu (**…**), choose **MangoHud 1% Low** and turn on **Show 1% low**.

**Update:** install the new version the same way, over the old one. Your setting is kept.

**Uninstall:** Decky → gear icon → **Plugins** → **⋯** next to MangoHud 1% Low → **Uninstall**. The plugin then takes its sections out of `presets.conf` again.

## How it works

Steam's performance overlay is MangoHud (mangoapp). Steam selects a level by telling MangoHud to use its built-in preset 2, 3 or 4. MangoHud reads `~/.config/MangoHud/presets.conf` and uses a section there in place of the built-in preset.

When the switch is on, the plugin writes sections for the presets 2, 3 and 4 to that file: the built-in presets plus `fps_metrics=0.01` (and, in levels 2 and 4, without the elements listed above). Then it makes MangoHud reload, so the change appears at once. When the switch is off, or when the plugin is uninstalled, it removes these sections again. Anything else in `presets.conf` stays as it is.

Notes:

- The plugin's sections are at the top of `presets.conf`, between the lines `# >>> MangoHud 1% Low (Decky plugin) >>>` and `# <<< MangoHud 1% Low (Decky plugin) <<<`. If you have your own `[preset 2]`, `[preset 3]` or `[preset 4]` in that file, the plugin's sections are used while the switch is on.
- MangoHud in desktop mode reads the same file, so with the switch on, its presets 2–4 also show the 1% low.
- **Reset 1% low** makes MangoHud reload its settings once more: each time MangoHud reads `fps_metrics`, it starts the 1% low over. Changing the overlay level does the same.
- No other plugin that changes Steam's overlay (such as MangoPeel) is needed, and it is better not to use one at the same time.

## Build

```bash
pnpm install
pnpm build
```

The plugin folder for the ZIP contains `dist/index.js`, `main.py`, `plugin.json`, `package.json`, `LICENSE` and `README.md`.

## Credits

- [MangoHud](https://github.com/flightlessmango/MangoHud) by flightlessmango and contributors, which measures and draws the 1% low (`fps_metrics`).
- [Decky Loader](https://github.com/SteamDeckHomebrew/decky-loader) and its plugin template.
- [MangoPeel](https://github.com/Gawah/MangoPeel) by Gawah, whose approach to finding mangoapp's configuration was the starting point.

## License

MIT, see [LICENSE](LICENSE).

This project is not affiliated with MangoHud or Valve.
