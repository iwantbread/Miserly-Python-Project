"""Install a per-user app-menu shortcut on Linux or Windows."""

import os
from pathlib import Path
import subprocess
import sys


def _desktop_value(value):
    return str(value).replace("\\", "\\\\").replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t")


def _desktop_argument(value):
    # Exec has its own quoting rules, in addition to the desktop file's string escaping.
    value = str(value).replace("%", "%%")
    for character in ('\\', '"', '$', '`'):
        value = value.replace(character, "\\" + character)
    return _desktop_value(f'"{value}"')


def install_shortcut(executable, script, icon):
    if sys.platform.startswith("linux"):
        data_dir = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
        menu = data_dir / "applications"
        menu.mkdir(parents=True, exist_ok=True)
        shortcut = menu / "miserly.desktop"
        command = [executable] if script is None else [executable, script]
        shortcut.write_text(
            "[Desktop Entry]\n"
            "Type=Application\n"
            "Name=Miserly\n"
            "Comment=Track your spending\n"
            f"Exec={' '.join(map(_desktop_argument, command))}\n"
            f"Icon={_desktop_value(icon)}\n"
            "Terminal=false\n"
            "Categories=Office;Finance;\n"
            "StartupWMClass=miserly\n",
            encoding="utf-8",
        )
        return shortcut

    if sys.platform == "win32":
        menu = Path(os.environ["APPDATA"]) / "Microsoft/Windows/Start Menu/Programs"
        menu.mkdir(parents=True, exist_ok=True)
        shortcut = menu / "Miserly.lnk"
        env = os.environ | {
            "MISERLY_SHORTCUT": str(shortcut),
            "MISERLY_EXECUTABLE": str(executable),
            "MISERLY_SCRIPT": f'"{script}"' if script else "",
            "MISERLY_ICON": str(icon.with_suffix(".ico")),
        }
        subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
             "$link = (New-Object -ComObject WScript.Shell).CreateShortcut($env:MISERLY_SHORTCUT); "
             "$link.TargetPath = $env:MISERLY_EXECUTABLE; "
             "$link.Arguments = $env:MISERLY_SCRIPT; "
             "$link.IconLocation = $env:MISERLY_ICON; "
             "$link.Save()"],
            env=env,
            check=True,
        )
        return shortcut

    raise OSError("Shortcut installation is supported on Linux and Windows.")
