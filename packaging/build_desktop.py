"""Build the desktop bundle on the target operating system."""

from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "ui" / "assets"

command = [
    sys.executable, "-m", "PyInstaller",
    "--noconfirm", "--windowed", "--onedir", "--name", "Miserly",
    "--specpath", "build", "--distpath", "dist", "--workpath", "build/pyinstaller",
    "--add-data", f"{ASSETS}:ui/assets",
]
if sys.platform == "win32":
    command += ["--icon", str(ASSETS / "miserly.ico")]

subprocess.run([*command, "main_gui.py"], cwd=ROOT, check=True)
