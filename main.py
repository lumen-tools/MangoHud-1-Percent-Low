"""MangoHud 1% Low: backend of the Decky plugin.

Steam's performance overlay is drawn by mangoapp (MangoHud). Steam selects a
level by writing "preset=N" to the file in mangoapp's MANGOHUD_CONFIGFILE.
MangoHud then reads ~/.config/MangoHud/presets.conf, where a "[preset N]"
section replaces the built-in preset N.

When the option is on, this plugin writes sections for the presets 2, 3 and 4
that add "fps_metrics=0.01" (the 1% low frame rate) to the built-in presets.
When it is off, it removes them again. Nothing else in presets.conf changes.
Afterwards mangoapp is asked to reload its configuration, so the change shows
at once.
"""

import json
import os

import decky

BEGIN = "# >>> MangoHud 1% Low (Decky plugin) >>>"
END = "# <<< MangoHud 1% Low (Decky plugin) <<<"
# MangoHud reads a section up to the next line in brackets. This one ends our
# last section, so lines that follow our block never become part of it.
END_SECTION = "[mangohud-1-percent-low-end]"

# Level 2 is a horizontal bar whose elements appear in the order of the preset
# options. "inherit" would put the 1% low at the far end of the bar, so the
# built-in preset 2 is written out here with fps_metrics right after fps.
# (MangoHud's preset 2 has been the same since version 0.7.1.)
# Levels 3 and 4 use MangoHud's fixed layout, which always shows fps_metrics
# right below the frame rate, so they inherit the built-in preset.
# To make room for the 1% low, level 2 leaves out the CPU and GPU power, and
# level 4 the app frame-time graph (gamescope "debug") and "Display Hz".
BLOCK_LINES = [
    BEGIN,
    "# Written by the Decky plugin \"MangoHud 1% Low\". Turn the option off in the",
    "# plugin (or uninstall it) to remove these lines.",
    "[preset 2]",
    "horizontal=1",
    "legacy_layout=0",
    "fps=1",
    "fps_metrics=0.01",
    "table_columns=20",
    "frame_timing=1",
    "frametime=0",
    "cpu_stats=1",
    "gpu_stats=1",
    "ram=1",
    "vram=1",
    "battery=1",
    "hud_no_margin=1",
    "gpu_power=0",
    "cpu_power=0",
    "battery_watt=1",
    "battery_time=1",
    "",
    "[preset 3]",
    "inherit",
    "fps_metrics=0.01",
    "",
    "[preset 4]",
    "inherit",
    "fps_metrics=0.01",
    "debug=0",
    "refresh_rate=0",
    "",
    END_SECTION,
    END,
]


def strip_block(text: str) -> str:
    """Returns text without our block (and without the blank line after it)."""
    lines = text.splitlines()
    out = []
    skipping = False
    for line in lines:
        s = line.strip()
        if s == BEGIN:
            skipping = True
            continue
        if skipping:
            if s == END:
                skipping = False
            continue
        out.append(line)
    while out and not out[0].strip():
        out.pop(0)
    result = "\n".join(out)
    return result + "\n" if result else ""


def with_block(text: str) -> str:
    """Returns text with our block at the top. At the top it is found first,
    so it is used even if the file has its own sections for these presets."""
    rest = strip_block(text)
    block = "\n".join(BLOCK_LINES) + "\n"
    return block + ("\n" + rest if rest else "")


def mangoapp_pids() -> list:
    pids = []
    for d in os.listdir("/proc"):
        if not d.isdigit():
            continue
        try:
            with open(f"/proc/{d}/comm") as f:
                if f.read().strip() == "mangoapp":
                    pids.append(int(d))
        except OSError:
            pass
    return pids


def process_env(pid: int) -> dict:
    try:
        with open(f"/proc/{pid}/environ", "rb") as f:
            raw = f.read()
    except OSError:
        return {}
    env = {}
    for item in raw.split(b"\0"):
        if b"=" in item:
            k, v = item.split(b"=", 1)
            env[k.decode(errors="replace")] = v.decode(errors="replace")
    return env


def presets_path_for(env: dict, fallback_home: str) -> str:
    """The path MangoHud reads presets from (see parse_preset_config)."""
    if env.get("MANGOHUD_PRESETSFILE"):
        return env["MANGOHUD_PRESETSFILE"]
    config_dir = env.get("XDG_CONFIG_HOME") or os.path.join(env.get("HOME") or fallback_home, ".config")
    return os.path.join(config_dir, "MangoHud", "presets.conf")


def presets_paths() -> list:
    """Presets files of all running mangoapp processes, plus the default one."""
    paths = [presets_path_for({}, decky.DECKY_USER_HOME)]
    for pid in mangoapp_pids():
        p = presets_path_for(process_env(pid), decky.DECKY_USER_HOME)
        if p not in paths:
            paths.append(p)
    return paths


def read_text(path: str) -> str:
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except FileNotFoundError:
        return ""


def write_presets(path: str, enabled: bool) -> bool:
    """Adds or removes our block. Returns True if the file changed."""
    old = read_text(path)
    new = with_block(old) if enabled else strip_block(old)
    if new == old or (not enabled and BEGIN not in old):
        return False
    if not new.strip():
        os.remove(path)
        return True
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(new)
    os.replace(tmp, path)
    return True


def reload_mangoapp() -> int:
    """mangoapp reloads when its config file is modified, and then reads the
    presets again. Write the file's own content back to it (no change in
    content, but a modification event). Returns how many were reloaded."""
    count = 0
    for pid in mangoapp_pids():
        cfg = process_env(pid).get("MANGOHUD_CONFIGFILE")
        if not cfg:
            continue
        try:
            with open(cfg, "r+b") as f:
                data = f.read()
                if not data:
                    continue
                f.seek(0)
                f.write(data)
            count += 1
        except OSError as e:
            decky.logger.warning(f"could not reload mangoapp {pid} ({cfg}): {e}")
    return count


class Plugin:
    def _settings_file(self) -> str:
        return os.path.join(decky.DECKY_PLUGIN_SETTINGS_DIR, "settings.json")

    def _load(self) -> dict:
        try:
            with open(self._settings_file()) as f:
                return json.load(f)
        except (OSError, ValueError):
            return {}

    def _save(self, settings: dict) -> None:
        os.makedirs(decky.DECKY_PLUGIN_SETTINGS_DIR, exist_ok=True)
        with open(self._settings_file(), "w") as f:
            json.dump(settings, f)

    def _apply(self, enabled: bool) -> bool:
        changed = False
        ok = True
        for path in presets_paths():
            try:
                changed |= write_presets(path, enabled)
            except OSError as e:
                ok = False
                decky.logger.error(f"could not update {path}: {e}")
        if changed:
            n = reload_mangoapp()
            decky.logger.info(f"1% low {'on' if enabled else 'off'}, reloaded {n} mangoapp process(es)")
        return ok

    async def get_enabled(self) -> bool:
        return bool(self._load().get("enabled", False))

    async def set_enabled(self, enabled: bool) -> bool:
        enabled = bool(enabled)
        settings = self._load()
        settings["enabled"] = enabled
        self._save(settings)
        return self._apply(enabled)

    async def reset(self) -> bool:
        """Start the 1% low over. mangoapp creates a new, empty 1% low
        calculation each time it reads fps_metrics from its config, so a
        reload is all it takes. Works whether the switch is on or off."""
        n = reload_mangoapp()
        decky.logger.info(f"1% low reset, reloaded {n} mangoapp process(es)")
        return n > 0

    async def _main(self):
        # Bring presets.conf in line with the saved setting (for example after
        # the file was edited or deleted by hand).
        self._apply(bool(self._load().get("enabled", False)))

    async def _unload(self):
        pass

    async def _uninstall(self):
        # Leave nothing behind: remove our presets again.
        self._apply(False)
