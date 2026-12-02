"""Copy only app source and artwork into an isolated mobile build directory."""

import argparse
from pathlib import Path
from shutil import copy2, copytree

ROOT = Path(__file__).resolve().parents[1]

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("platform", choices=("android", "ios"))
args = parser.parse_args()
stage = ROOT / "build" / f"mobile-{args.platform}"
stage.mkdir(parents=True, exist_ok=True)

# Qt's Android tool expects a file named main.py.
copy2(ROOT / "main_gui.py", stage / "main.py")
copy2(ROOT / "desktop_shortcut.py", stage)
for package in ("DatabaseModule", "ui"):
    target = stage / package
    target.mkdir(exist_ok=True)
    for module in (ROOT / package).glob("*.py"):
        copy2(module, target)
copytree(ROOT / "ui" / "assets", stage / "ui" / "assets", dirs_exist_ok=True)
print(stage)
